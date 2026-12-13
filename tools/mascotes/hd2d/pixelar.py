#!/usr/bin/env python3
"""HD-2D v2, etapa 2 (numpy/Pillow/scipy): transforma os passes de render_passes.py em pixel art "premium".

Por material (cor da rampa x classe: metal / escamas / tecido / pele-penas / pelagem / gel / olho / gema) uma paleta de 7 tons com
mudança de matiz (luz quente, sombra fria arroxeada). A iluminação é calculada aqui a partir da normal de câmera:
  - luz principal dramática de cima/frente-esquerda (difusa),    - AO escurecendo dobras e contato,
  - luz de recorte (rim) intensa do lado oposto (direita/atrás), - brilho especular nítido (1-2 px) em metal/olhos/gemas/gel.
Dithering Bayer SELETIVO: só metais, escamas e tecidos, e só na faixa de transição entre dois tons.
Contorno: 1 px, tom escuro da própria cor (levemente mais claro do lado da luz), quase-preto só onde a silhueta encontra o fundo.
Linhas internas só onde uma peça passa na frente de outra (salto de profundidade) e nas fitas de tinta do toon.
Limpeza de pixels órfãos, buracos de 1 px e tons isolados.

Uso: python3 pixelar.py PASSES_DIR SAIDA_DIR [--j 1] [--clipes idle,falar]
Entrada: PASSES_DIR/meta.json + rampa.png + <clipe>/<kk>_{a,n,z,o}.png     Saída: SAIDA/<clipe>.png, <clipe>_rim.png, sprite.json
"""
import argparse, colorsys, json, pathlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

AQUI = pathlib.Path(__file__).resolve().parent
CFG = json.loads((AQUI / "especies_hd2d.json").read_text())
L = np.array([-0.52, 0.64, 0.57]); L /= np.linalg.norm(L)        # luz principal: cima, frente, esquerda da tela
RIMDIR = np.array([0.86, 0.18, -0.48]); RIMDIR /= np.linalg.norm(RIMDIR)   # luz de recorte: direita/atrás
H = (L + np.array([0, 0, 1.0])); H /= np.linalg.norm(H)
BAYER4 = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16.0
NT = 7
DITHER = {1, 2, 3}                       # metal, escamas, tecido
CL = CFG["classeId"]
TINTA = np.array([12, 9, 24], np.float32)


# ------------------------------------------------------------------ paletas
def hue_mix(h, alvo, t):
    d = ((alvo - h + 0.5) % 1.0) - 0.5
    return (h + d * t) % 1.0


AZUL = 0.60          # alvo do esfriamento das sombras (azul)
QUENTE_LUZ = 0.105   # alvo do aquecimento das luzes (amarelo-laranja)


def desloca_matiz(h, alvo, graus_max):
    """Desloca h em direção a alvo pelo caminho mais curto do círculo, no máximo graus_max (nunca passa disso)."""
    d = ((alvo - h + 0.5) % 1.0) - 0.5
    lim = graus_max / 360.0
    return (h + float(np.clip(d, -lim, lim))) % 1.0


def paleta(rgb, cls):
    """7 tons (0 sombra funda fria ... 6 brilho quente) de uma cor, em HSV. A identidade da cor se mantém: a sombra só
    esfria de leve (matiz até ~25 graus rumo ao azul pelo caminho mais curto, menos nas cores vivas e quentes, quase nada
    no que é saturado demais; brancos/cinzas/pretos ganham um leve azul-acinzentado) e a luz só esquenta de leve."""
    r, g, b = (np.array(rgb, np.float32) / 255.0)
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    forte = cls in (1, 5)
    dn = np.array([0.34, 0.235, 0.12]) * (0.55 + 0.75 * min(v, 1.0)) * (1.12 if forte else 1.0)
    cresc = 1.0 + max(0.0, 0.45 - v) * 1.5                      # cores escuras ganham realce maior
    up = np.array([0.085, 0.165, 0.265]) * cresc * (1.10 if forte else 1.0)
    vs = np.concatenate([v - dn, [v], v + up])
    if v > 0.82:                                                # claros: sem espaço para clarear, abre mais para baixo
        vs = np.concatenate([v - dn * 1.18, [v], np.minimum(1.0, v + up * 0.5)])
    vs = np.clip(vs, 0.045, 1.0)
    cromatica = float(np.clip((s - 0.07) / 0.23, 0.0, 1.0))     # 0 em brancos/cinzas, 1 em cores com cor de verdade
    quente = (h < 0.17 or h > 0.93)                             # vermelho/laranja/amarelo: o caminho ao azul passa por magenta/verde
    alvo_s = AZUL
    gmax = 26.0
    if 0.02 <= h < 0.17:                                        # laranja/amarelo escurecem rumo ao vermelho-tijolo, não ao verde
        alvo_s, gmax = 0.0, 16.0
    elif quente:                                                # vermelhos: quase parados (para não virar rosa)
        alvo_s, gmax = 0.97, 7.0
    gmax *= 1.0 - 0.35 * max(0.0, s - 0.6) / 0.4                # cores muito saturadas deslocam menos
    out = []
    for i in range(NT):
        w = (i - 3) / 3.0
        if w < 0:
            f = -w                                              # 0..1 rumo à sombra mais funda
            if cromatica > 0:
                hc = desloca_matiz(h, alvo_s, gmax * f)
            else:
                hc = h
            hn = AZUL - 0.03                                    # neutros: azul-acinzentado leve
            h2 = hc if cromatica >= 1 else (hn if cromatica == 0 else hue_mix(hn, hc, cromatica))
            s2 = s * (1.0 + 0.06 * f * cromatica) + (1.0 - cromatica) * (0.025 + 0.085 * f) * (0.6 + 0.4 * min(1.0, (1 - v) * 2))
        elif w > 0:
            hc = desloca_matiz(h, QUENTE_LUZ, 9.0 * w) if cromatica > 0 else h
            h2 = hc if cromatica >= 1 else hue_mix(0.10, hc, cromatica)
            s2 = s * (1.0 - 0.20 * w) + (1.0 - cromatica) * 0.035 * w
        else:
            h2, s2 = h, s * 1.02
        s2 = float(np.clip(s2, 0, 1))
        c = colorsys.hsv_to_rgb(h2, s2, float(vs[i]))
        out.append([int(min(255, max(0, round(x * 255)))) for x in c])
    return np.array(out, np.uint8)


def classe_refinada(rgb, cls):
    """Classe 'misto' (pato/pinguim: corpo único com roupa, penas e pele): separa tecido de pele por cor."""
    if cls != CL["misto"]:
        return cls
    r, g, b = (np.array(rgb) / 255.0)
    h, sv, v = colorsys.rgb_to_hsv(r, g, b)
    if sv < 0.32 and 0.10 < v < 0.62:
        return CL["tecido"]
    return cls


# ------------------------------------------------------------------ utilidades vetorizadas
def deslocar(a, dy, dx, fill=0):
    out = np.full_like(a, fill)
    H_, W_ = a.shape[:2]
    ys, yd = (slice(max(dy, 0), H_ + min(dy, 0)), slice(max(-dy, 0), H_ + min(-dy, 0)))
    xs, xd = (slice(max(dx, 0), W_ + min(dx, 0)), slice(max(-dx, 0), W_ + min(-dx, 0)))
    out[ys, xs] = a[yd, xd]
    return out


V4 = ((0, 1), (0, -1), (1, 0), (-1, 0))
V8 = V4 + ((1, 1), (1, -1), (-1, 1), (-1, -1))


def moda_ultimo(key, valido):
    """Moda de key (C,C,N) entre amostras válidas -> (C,C) (0 onde nada válido)."""
    eq = (key[..., :, None] == key[..., None, :]) & valido[..., None, :] & valido[..., :, None]
    cnt = eq.sum(-1)
    idx = cnt.argmax(-1)
    return np.take_along_axis(key, idx[..., None], -1)[..., 0], cnt.max(-1) > 0


def blocos(x, C, S):
    return x.reshape(C, S, C, S, *x.shape[2:]).swapaxes(1, 2).reshape(C, C, S * S, *x.shape[2:])


# ------------------------------------------------------------------ um quadro
def ler_quadro(d, k, C, S):
    a = np.asarray(Image.open(d / f"{k:02d}_a.png").convert("RGBA"))
    n = np.asarray(Image.open(d / f"{k:02d}_n.png").convert("RGBA"))
    z = np.asarray(Image.open(d / f"{k:02d}_z.png").convert("RGBA"))[..., 0].astype(np.float32) / 255
    o = Image.open(d / f"{k:02d}_o.png").convert("RGBA")
    o = np.asarray(o)
    cheio = a[..., 3] > 127
    mag = (a[..., 0] > 240) & (a[..., 1] < 20) & (a[..., 2] > 240) & cheio
    cb, mb = blocos(cheio, C, S), blocos(mag, C, S)
    cov = cb.mean(-1)
    op = cov >= 0.45
    code = (a[..., 0].astype(np.int64) << 16) | (a[..., 1].astype(np.int64) << 8) | a[..., 2]
    ident = np.rint(n[..., 2].astype(np.float32)).astype(np.int64)    # id de material (azul, 0..255)
    key = blocos((code << 8) | ident, C, S)
    kv = cb & ~mb
    chave, tem = moda_ultimo(key, kv)
    ink = mb.sum(-1) / np.maximum(cb.sum(-1), 1)
    nx = (blocos(n[..., 0], C, S).astype(np.float32) / 255 * 2 - 1)
    ny = (blocos(n[..., 1], C, S).astype(np.float32) / 255 * 2 - 1)
    w = cb.astype(np.float32)
    ws = np.maximum(w.sum(-1), 1)
    nxm, nym = (nx * w).sum(-1) / ws, (ny * w).sum(-1) / ws
    nz = np.sqrt(np.maximum(0, 1 - nxm ** 2 - nym ** 2))
    nm = np.stack([nxm, nym, nz], -1)
    nm /= np.maximum(np.linalg.norm(nm, axis=-1, keepdims=True), 1e-6)
    zb = np.where(cb, blocos(z, C, S), 0).max(-1)
    # AO: 2x2 amostras por pixel, ponderada pela cobertura do próprio passe
    So = o.shape[0] // C
    ob = blocos(o[..., 0].astype(np.float32) / 255, C, So); oa = blocos(o[..., 3] > 127, C, So).astype(np.float32)
    ao = (ob * oa).sum(-1) / np.maximum(oa.sum(-1), 1)
    return op, chave, tem, ink, nm, zb, ao


def preencher_vizinho(chave, valido, alvo, iters=3):
    """Pixels sem cor (fita de tinta pura) herdam a cor mais comum dos vizinhos válidos."""
    chave = chave.copy(); valido = valido.copy()
    for _ in range(iters):
        falta = alvo & ~valido
        if not falta.any():
            break
        viz = np.stack([deslocar(chave, dy, dx) for dy, dx in V8], -1)
        vv = np.stack([deslocar(valido, dy, dx, False) for dy, dx in V8], -1)
        eq = (viz[..., :, None] == viz[..., None, :]) & vv[..., None, :] & vv[..., :, None]
        cnt = eq.sum(-1)
        idx = cnt.argmax(-1)
        novo = np.take_along_axis(viz, idx[..., None], -1)[..., 0]
        ok = falta & (cnt.max(-1) > 0)
        chave = np.where(ok, novo, chave); valido |= ok
    return chave, valido


def limpar(op):
    """Órfãos fora, buracos de 1 px dentro, pontas de 1 px."""
    for _ in range(2):
        P = np.pad(op, 1)
        viz = sum(P[1 + dy:P.shape[0] - 1 + dy, 1 + dx:P.shape[1] - 1 + dx].astype(int) for dy, dx in V4)
        op = op & (viz >= 2)
        P = np.pad(op, 1)
        viz = sum(P[1 + dy:P.shape[0] - 1 + dy, 1 + dx:P.shape[1] - 1 + dx].astype(int) for dy, dx in V4)
        op = op | (~op & (viz >= 3))
    lab, n = ndi.label(op, structure=np.ones((3, 3)))
    if n > 1:
        tam = ndi.sum(op, lab, range(1, n + 1))
        for i, t in enumerate(tam, 1):
            if t < 6:
                op[lab == i] = False
    return op


class Estilo:
    def __init__(self, planos):
        self.planos = planos
        self.cache = {}

    def pal(self, rgb, cls):
        k = (rgb, cls)
        if k not in self.cache:
            self.cache[k] = paleta(rgb, cls)
        return self.cache[k]


def processar_quadro(passes, k, C, S, planos, pal_cache):
    op, chave, tem, ink, nm, zb, ao = ler_quadro(passes, k, C, S)
    op = limpar(op)
    chave, tem = preencher_vizinho(chave, tem & op, op)
    op &= tem
    linha_tinta = op & (ink >= 0.5)          # fitas de tinta grossas do toon viram linhas escuras internas
    cor = (chave >> 8)
    ident = (chave & 255)
    rgb = np.stack([(cor >> 16) & 255, (cor >> 8) & 255, cor & 255], -1).astype(np.int64)
    # ---------------- paletas por (cor, classe)
    flat = (rgb[..., 0] << 16 | rgb[..., 1] << 8 | rgb[..., 2])
    pid_key = (flat << 8) | ident
    ys, xs = np.nonzero(op)
    uniq, inv = np.unique(pid_key[ys, xs], return_inverse=True)
    pals = np.zeros((len(uniq), NT, 3), np.uint8)
    cls_u = np.zeros(len(uniq), int)
    plano_u = np.zeros(len(uniq), bool)
    for i, kk in enumerate(uniq):
        c, idn = int(kk >> 8), int(kk & 255)
        rgb_c = ((c >> 16) & 255, (c >> 8) & 255, c & 255)
        cls_u[i] = classe_refinada(rgb_c, idn)
        plano_u[i] = planos.get(rgb_c, False) or max(rgb_c) < 10
        kc = (rgb_c, cls_u[i])
        if kc not in pal_cache:
            pal_cache[kc] = paleta(rgb_c, cls_u[i])
        pals[i] = pal_cache[kc]
    pid = np.full((C, C), -1, int); pid[ys, xs] = inv
    cls = np.zeros((C, C), int); cls[ys, xs] = cls_u[inv]
    plano = np.zeros((C, C), bool); plano[ys, xs] = plano_u[inv]
    # ---------------- iluminação
    nl = nm @ L
    diff = np.clip(nl, 0, 1)
    sky = 0.5 + 0.5 * nm[..., 1]
    m_ = op.astype(np.float32)
    ao = ndi.gaussian_filter(ao * m_, 0.8) / np.maximum(ndi.gaussian_filter(m_, 0.8), 1e-3)
    aoe = np.clip((ao - 0.30) / 0.70, 0, 1) ** 1.35
    amb = 0.16 + 0.24 * sky
    I = amb * (0.30 + 0.70 * aoe) + 0.72 * diff ** 0.9 * (0.45 + 0.55 * aoe)
    tonef = np.clip((I - 0.13) / 0.78 * 5.0, 0, 6)
    # rim (luz de recorte): perto da silhueta e voltado para o lado oposto à luz principal
    dist = ndi.distance_transform_edt(np.pad(op, 1))[1:-1, 1:-1]
    nr = nm @ RIMDIR
    fres = 1 - np.clip(nm[..., 2], 0, 1)
    rimf = np.clip((nr - 0.18) / 0.55, 0, 1) * np.clip(fres * 1.6, 0, 1) * np.clip(1 - (dist - 1) / 3.2, 0, 1)
    rimf *= (0.55 + 0.45 * aoe)
    rim_lvl = np.digitize(rimf, [0.22, 0.45, 0.70])   # 0..3  -> alpha 0, 90, 170, 255
    # ---------------- quantização dos tons (dithering só em metal/escamas/tecido e só na transição)
    yy, xx = np.mgrid[0:C, 0:C]
    bay = BAYER4[yy % 4, xx % 4]
    fl = np.floor(tonef); fr = tonef - fl
    dith = np.isin(cls, list(DITHER))
    passo = np.clip((fr - 0.5) * 2.4 + 0.5, 0, 1)
    tom_d = fl + (passo > bay)
    tom_p = np.floor(tonef + 0.5)
    tom = np.where(dith, tom_d, tom_p).astype(int)
    tom = np.where(rim_lvl >= 2, np.minimum(tom + 1, NT - 1), tom)
    # suaviza tons isolados nas classes sem dithering (3 ou 4 vizinhos iguais e diferentes de mim)
    for _ in range(1):
        viz = np.stack([deslocar(tom, dy, dx, -9) for dy, dx in V4], -1)
        for t in range(NT):
            cnt = (viz == t).sum(-1)
            troca = op & ~dith & (cnt >= 3) & (tom != t)
            tom = np.where(troca, t, tom)
    # ---------------- especular
    nh = np.clip(nm @ H, 0, 1)
    sp = np.zeros((C, C), np.float32)
    pw = np.select([cls == 1, cls == 5, cls == 4, cls == 7, cls == 2], [55, 70, 120, 80, 32], 0)
    liga = pw > 0
    sp[liga] = nh[liga] ** pw[liga]
    lim_sp = np.select([cls == 1, cls == 5, cls == 4, cls == 7, cls == 2], [0.50, 0.55, 0.40, 0.62, 0.72], 2.0)
    spec = op & (sp >= lim_sp) & (aoe > 0.35)
    # olhos: 1 pixel de brilho por olho (o ponto mais especular de cada componente)
    olho = op & (cls == 4)
    if olho.any():
        lab, n = ndi.label(olho)
        for i in range(1, n + 1):
            m = lab == i
            if m.sum() < 2:
                continue
            v = np.where(m, nh, -1)
            yb, xb = np.unravel_index(v.argmax(), v.shape)
            spec[yb, xb] = True
    # ---------------- cor final
    img = np.zeros((C, C, 4), np.uint8)
    base = np.zeros((C, C, 3), np.uint8)
    pidc = np.maximum(pid, 0)
    tomc = np.clip(tom, 0, NT - 1)
    base[op] = pals[pidc, tomc][op]
    planom = op & plano
    base[planom] = rgb[planom].astype(np.uint8)       # cores sem sombra (autor marcou como planas) ficam planas
    # brilho especular: tom mais alto clareado em direção a um branco quente; olhos ganham branco puro
    topo = pals[pidc, NT - 1].astype(np.float32)
    bril = np.clip(topo * 0.45 + np.array([255, 246, 226], np.float32) * 0.55, 0, 255)
    bril[cls == 4] = (255, 255, 255)
    spec &= ~planom | (cls == 4)
    base[spec] = bril[spec].astype(np.uint8)
    # linhas internas: salto de profundidade (a peça de trás ganha 1 px escuro) e fitas de tinta
    lin = np.zeros((C, C), bool)
    for dy, dx in V4:
        q = deslocar(zb, dy, dx); qo = deslocar(op, dy, dx, False)
        lin |= op & qo & (q - zb > 0.028)
    lin &= ~plano
    lin |= linha_tinta & ~plano
    t0 = pals[pidc, 0].astype(np.float32)
    linc = np.clip(t0 * 0.80 + TINTA * 0.20, 0, 255)
    base[lin] = linc[lin].astype(np.uint8)
    img[op, :3] = base[op]; img[op, 3] = 255
    # contorno externo de 1 px (tom escuro da própria cor; mais claro do lado da luz)
    fora = ~op
    cont = np.zeros((C, C, 3), np.float32); tem_c = np.zeros((C, C), bool); mais_escuro = np.full((C, C), 1e9)
    for (dy, dx), lit in (((0, 1), True), ((1, 0), True), ((0, -1), False), ((-1, 0), False)):
        # vizinho opaco em (y+dy, x+dx). Se o vizinho está à direita/abaixo, o contorno fica à esquerda/acima = lado da luz
        po = deslocar(pid, -dy, -dx, -1)           # valor de pid em (y+dy, x+dx)
        ok = fora & (po >= 0)
        t0v = pals[np.maximum(po, 0), 0].astype(np.float32)
        fator = 0.78 if lit else 0.50
        cand = t0v * fator + TINTA * (1 - fator) * 0.55
        lum = cand.sum(-1)
        melhor = ok & (lum < mais_escuro)
        cont[melhor] = cand[melhor]; mais_escuro[melhor] = lum[melhor]; tem_c |= ok
    img[tem_c, :3] = np.clip(cont[tem_c], 0, 255).astype(np.uint8)
    img[tem_c, 3] = 255
    corpo = op.copy()
    # rim: máscara branca com alfa = intensidade (só dentro do sprite)
    rim = np.zeros((C, C), np.uint8)
    rim[op] = np.array([0, 90, 170, 255], np.uint8)[rim_lvl[op]]
    # no contorno do lado da luz de recorte: 1 px de brilho fraco (o halo fica por conta do app)
    return img, rim, corpo


def quadro_job(args):
    passes, nome, C, S, planos, ks = args
    cache = {}
    return [processar_quadro(pathlib.Path(passes) / nome, k, C, S, planos, cache) for k in ks]


def ler_rampa(caminho):
    im = np.asarray(Image.open(caminho).convert("RGB"))
    Hh = im.shape[0]
    linhas = {}
    for r in range(32):
        y = Hh - 1 - (r * (Hh // 32) + (Hh // 64))
        base = tuple(int(v) for v in im[y, 200])
        plano = tuple(im[y, 40]) == tuple(im[y, 250])
        linhas[base] = plano
    return linhas


def medir_altura(corpo):
    ys, xs = np.nonzero(corpo)
    q1, q3 = np.percentile(xs, [25, 75])
    m = (xs >= q1) & (xs <= q3)
    return int(ys[m].max() - ys[m].min() + 1)


def processar_clipe(passes, nome, m, C, S, planos, saida):
    ks = list(range(m["quadros"]))
    res = quadro_job((str(passes), nome, C, S, planos, ks))
    imgs = [r[0] for r in res]; rims = [r[1] for r in res]; corpos = [r[2] for r in res]
    # pés em peY nos quadros sem pulo: corrige desvios de até 3 px (pose inclinada, pé afundando) com deslocamento vertical inteiro;
    # o lift gravado é medido no próprio sprite (linha mais baixa) para ficar sempre coerente com o que foi desenhado
    peY = CFG["peY"]
    lifts = []
    for i in range(len(imgs)):
        ys = np.nonzero(imgs[i][..., 3] > 0)[0]
        d = peY - int(ys.max())
        # pé abaixo do chão (aterrissagem com squash) nunca é válido: sobe até 8 px
        if (-8 <= d < 0) or (abs(d) <= 3 and (m["lift"][i] == 0 or abs(d) <= 1)):
            if d != 0:
                imgs[i] = np.roll(imgs[i], d, 0); rims[i] = np.roll(rims[i], d, 0); corpos[i] = np.roll(corpos[i], d, 0)
            d = 0
        lifts.append(max(0, d) if d > 1 else 0)
    Image.fromarray(np.concatenate(imgs, 1), "RGBA").save(saida / f"{nome}.png")
    rg = np.zeros((C, C * len(rims), 4), np.uint8)
    rg[..., :3] = 255; rg[..., 3] = np.concatenate(rims, 1)
    Image.fromarray(rg, "RGBA").save(saida / f"{nome}_rim.png")
    tira = np.concatenate([im[..., 3] for im in imgs], 1) > 0
    caixa = [C, C, 0, 0]
    for i in range(len(imgs)):
        ys, xs = np.nonzero(tira[:, i * C:(i + 1) * C])
        if len(ys):
            caixa = [min(caixa[0], int(xs.min())), min(caixa[1], int(ys.min())), max(caixa[2], int(xs.max()) + 1), max(caixa[3], int(ys.max()) + 1)]
    return nome, corpos[0], lifts, caixa


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("passes"); ap.add_argument("saida")
    ap.add_argument("--clipes", default="")
    ap.add_argument("--j", type=int, default=1)
    a = ap.parse_args()
    P, O = pathlib.Path(a.passes), pathlib.Path(a.saida); O.mkdir(parents=True, exist_ok=True)
    meta = json.loads((P / "meta.json").read_text())
    planos = ler_rampa(P / "rampa.png")
    C = meta["cel"]; S = meta["super"]
    sel = a.clipes.split(",") if a.clipes else list(meta["clipes"])
    corpo0 = None
    if a.j > 1:
        with ProcessPoolExecutor(a.j) as ex:
            futs = [ex.submit(processar_clipe, P, n, meta["clipes"][n], C, S, planos, O) for n in sel]
            res = [f.result() for f in futs]
    else:
        res = [processar_clipe(P, n, meta["clipes"][n], C, S, planos, O) for n in sel]
    lifts = {}
    caixa = [C, C, 0, 0]
    for nome, c0, lf, cx in res:
        lifts[nome] = lf
        caixa = [min(caixa[0], cx[0]), min(caixa[1], cx[1]), max(caixa[2], cx[2]), max(caixa[3], cx[3])]
        if nome == "idle":
            corpo0 = c0
    info = {"versao": 2, "cel": C, "peY": meta["peY"], "fps": int(meta["fps"]),
            "alturaPx": medir_altura(corpo0) if corpo0 is not None else meta["alturaPx"],
            "cabeca": meta["cabeca"], "caixa": caixa, "clipes": {}}
    loops = set(CFG["loops"])
    for n in sel:
        m = meta["clipes"][n]
        info["clipes"][n] = {"quadros": m["quadros"], "dur": round(m["dur"], 3), "loop": n in loops, "lift": lifts[n]}
        print(n, m["quadros"], flush=True)
    (O / "sprite.json").write_text(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()
