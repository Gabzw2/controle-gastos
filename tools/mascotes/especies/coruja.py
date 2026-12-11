"""Espécie Coruja (motor SDF): sábia, contadora, da noite, feiticeira e das neves.

Estilo vinil: cabeça grande fundida ao corpo, discos faciais claros, olhos enormes com brilho,
bico curtinho, asinhas e pés com união suave. Roupas = offset da SDF do corpo (peças separadas).
"""
import math

import numpy as np

from sdf3d import (M_COURO, M_OURO, M_PLASTICO, M_TECIDO, M_VIDRO, M_VINIL, material, capsule, curve_tube, ellipsoid,
                   half_space, hexc, intersect, rounded_box, rounded_cone, rounded_cylinder, sphere, torus, union)

ESPECIE = {"id": "coruja", "nome": "Coruja"}
USA_SDF = True

BICO = "#F2A93B"
BICO_ESC = "#D98A24"
ROSA = "#F4A3A0"

HEAD_C = np.array([0.0, 0.60, 0.03])
HEAD_R = np.array([0.355, 0.29, 0.30])
TORSO_C = np.array([0.0, 0.265, -0.015])
TORSO_R = np.array([0.305, 0.265, 0.29])


def zt(x, y, off=0.0):
    """z da superfície frontal do torso em (x, y)."""
    q = 1 - (x / (TORSO_R[0] + off)) ** 2 - ((y - TORSO_C[1]) / (TORSO_R[1] + off)) ** 2
    return TORSO_C[2] + (TORSO_R[2] + off) * math.sqrt(max(q, 0.0))


def _dir(az, el):
    a, e = math.radians(az), math.radians(el)
    return np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])


def head_pt(az, el, off=0.0):
    return tuple(HEAD_C + (HEAD_R + off) * _dir(az, el))


def torso_pt(az, el, off=0.0):
    return tuple(TORSO_C + (TORSO_R + off) * _dir(az, el))


class Base:
    pass


def partes(cor="#A47C5C", barriga="#EBD5B0", disco="#F8EBD3", asa="#7E5A41", tufo=None, pe=BICO, bico=BICO,
           rosa=ROSA, tufos=True, bochechas=True, tint_barriga=True):
    b = Base()
    tufo = tufo or asa
    torso = ellipsoid(TORSO_C, TORSO_R, cor, soft=0.1)
    if tint_barriga:
        torso = torso.tint(ellipsoid((0, 0.235, 0.14), (0.225, 0.2, 0.18), barriga), barriga, soft=0.07)
    b.torso = torso
    head = ellipsoid(HEAD_C, HEAD_R, cor, soft=0.1)
    # discos faciais levemente elevados (formato de coração)
    discos = []
    for sx in (1, -1):
        c = np.array(head_pt(sx * 23, 3, -0.03))
        discos.append(ellipsoid(tuple(c), (0.155, 0.15, 0.042), disco, soft=0.04, rot=(0, sx * 24, 0)))
    ponte = ellipsoid((0, 0.64, 0.285), (0.06, 0.09, 0.05), disco, soft=0.03)
    head = union(head, *discos, ponte, k=0.035)
    if bochechas:
        for sx in (1, -1):
            head = head.tint(sphere(head_pt(sx * 46, -13, 0.0), 0.05, rosa), rosa, soft=0.028, amount=0.85)
    b.head = head
    b.asa_e = ellipsoid((0.30, 0.29, -0.02), (0.058, 0.165, 0.125), asa, soft=0.03, rot=(8, 0, 9))
    b.asa_d = ellipsoid((-0.30, 0.29, -0.02), (0.058, 0.165, 0.125), asa, soft=0.03, rot=(8, 0, -9))
    b.rabo = rounded_cone((0, 0.2, -0.25), (0, 0.13, -0.34), 0.1, 0.055, asa, soft=0.05)
    b.bico = union(rounded_cone((0, 0.635, 0.30), (0, 0.548, 0.388), 0.046, 0.012, bico, soft=0.02),
                   ellipsoid((0, 0.627, 0.29), (0.05, 0.036, 0.03), bico, soft=0.02), k=0.02)
    pes = []
    for sx in (1, -1):
        x = 0.1 * sx
        pes.append(capsule((x, 0.07, 0.03), (x, 0.028, 0.06), 0.046, pe, soft=0.05))
        pes.append(ellipsoid((x, 0.022, 0.09), (0.07, 0.022, 0.085), pe, soft=0.02))
        for dx in (-0.04, 0, 0.04):
            pes.append(ellipsoid((x + dx, 0.02, 0.165 - abs(dx) * 0.5), (0.026, 0.019, 0.036), pe, soft=0.02))
    b.pes = union(*pes, k=0.02)
    tf = []
    if tufos:
        for sx in (1, -1):
            a = np.array(head_pt(sx * 36, 52, -0.06))
            tip = a + np.array([sx * 0.075, 0.125, -0.025])
            tf.append(rounded_cone(tuple(a), tuple(tip), 0.08, 0.02, tufo, soft=0.04))
    b.tufos = union(*tf, k=0.01) if tf else None
    return b


def montar_corpo(b, extras=()):
    s = union(b.torso, b.head, k=0.14)
    s = union(s, b.asa_e, b.asa_d, k=0.03)
    s = union(s, b.rabo, k=0.05)
    s = union(s, b.pes, k=0.035)
    s = union(s, b.bico, k=0.03)
    if b.tufos is not None:
        s = union(s, b.tufos, k=0.05)
    for e in extras:
        s = union(s, e)
    return s


def olhos_padrao(m, r=0.09, iris="#E8A33A", pupila="#17110f", **kw):
    x, y, z = head_pt(20, 3, -0.034)
    div = kw.pop("diverge", 0.06)
    hl = ((-0.3, 0.34, 0.2), (0.26, -0.32, 0.09))
    hl_r = tuple((-dx, dy, s) for dx, dy, s in hl)
    base = kw.pop("base", "#24160f")
    layers = [(26, pupila), (60, iris)]
    m.olho("e", (x, y, z), r, look=(div, 0, 1), layers=layers, base=base, highlights=hl, **kw)
    m.olho("d", (-x, y, z), r, look=(-div, 0, 1), layers=layers, base=base, highlights=hl_r, **kw)
    return x, y, z


def _casaco(b, t=0.024, y0=0.10, y1=0.45, cor="#888888", manga_y=0.25, mangas=True):
    regiao = intersect(half_space((0, -1, 0), (0, y0, 0)), half_space((0, 1, 0), (0, y1, 0)))
    casco = intersect(b.torso.offset(t), regiao, k=0.02)
    ms = []
    if mangas:
        for asa in (b.asa_e, b.asa_d):
            ms.append(intersect(asa.offset(t * 0.9), half_space((0, -1, 0), (0, manga_y, 0)), k=0.015))
    s = union(casco, *ms, k=0.03)
    return s.recolor(lambda p, c: np.broadcast_to(hexc(cor), c.shape).copy())


def _plano(fn, cor):
    return fn.recolor(lambda p, c: np.broadcast_to(hexc(cor), c.shape).copy())


def _estrela(c, r, cor, esp=0.012, rot=(0, 0, 0)):
    """Estrela de 6 pontas (3 barras cruzadas) em geometria."""
    barras = [rounded_box((0, 0, 0), (r * 2, r * 0.42, esp), esp * 0.45, cor, rot=(0, 0, a)) for a in (0, 60, 120)]
    return union(*barras, k=0.004).rotate(*rot).move(*c)


# ---------------------------------------------------------------------------
def _penas(m, b, cor, nome="penas_peito"):
    """Marquinhas em V no peito: peça de geometria nítida colada na superfície."""
    pts = [(0.0, 0.40), (-0.075, 0.345), (0.075, 0.345), (0.0, 0.29), (-0.14, 0.29), (0.14, 0.29),
           (-0.075, 0.235), (0.075, 0.235), (0.0, 0.18), (-0.14, 0.2), (0.14, 0.2), (-0.075, 0.125), (0.075, 0.125)]
    vs = []
    for x, y in pts:
        z = zt(x, y, -0.004)
        for sg in (1, -1):
            vs.append(ellipsoid((x + sg * 0.017, y + 0.006, z), (0.026, 0.0085, 0.04), cor, soft=0.004, rot=(0, 0, -sg * 38)))
    forma = intersect(union(*vs, k=0.0), b.torso.offset(0.005), k=0.0)
    m.peca(nome, forma, mat=M_VINIL, res=130, tris=1500)


def _skin_classico(m):
    b = partes()
    m.corpo(montar_corpo(b), tris=8000)
    olhos_padrao(m)
    _penas(m, b, "#C9A27A")


def _skin_contadora(m):
    b = partes(cor="#A47C5C", barriga="#EBD5B0")
    m.corpo(montar_corpo(b), tris=6500)
    x, y, z = olhos_padrao(m, r=0.08)
    # óculos redondos: aros escuros + lentes de vidro + ponte + hastes
    aros, vid = [], []
    for sx in (1, -1):
        c = (sx * x, y, z + 0.07)
        aros.append(torus(c, 0.122, 0.0135, "#2A2A33", soft=0.01, rot=(90, 0, 0)))
        vid.append(rounded_cylinder(c, 0.12, 0.008, 0.003, "#DDEFF8", rot=(90, 0, 0)))
        aros.append(capsule((sx * (x + 0.118), y + 0.005, z + 0.06), (sx * 0.355, y + 0.01, z - 0.1), 0.01, "#2A2A33"))
    aros.append(curve_tube((x - 0.12, y + 0.01, z + 0.07), (0, y + 0.04, z + 0.09), (-x + 0.12, y + 0.01, z + 0.07),
                           0.0105, 0.0105, "#2A2A33"))
    m.peca("oculos", union(*aros, k=0.006), mat=M_PLASTICO, res=110, tris=1400)
    m.peca("oculos_vidro", union(*vid, k=0.0), mat=M_VIDRO, res=70, tris=500)
    # gola de camisa + gravata vermelha
    gola = union(rounded_box((0.05, 0.395, zt(0.05, 0.395) + 0.0), (0.1, 0.055, 0.03), 0.012, "#F5F0E6", rot=(20, 10, 30)),
                 rounded_box((-0.05, 0.395, zt(0.05, 0.395) + 0.0), (0.1, 0.055, 0.03), 0.012, "#F5F0E6", rot=(20, -10, -30)), k=0.01)
    m.peca("gola", gola, mat=M_TECIDO, res=60, tris=400)
    nozinho = sphere((0, 0.385, zt(0, 0.385) + 0.012), 0.028, "#B52B35")
    laco = union(rounded_cone((0.0, 0.375, zt(0, 0.375) + 0.01), (0.0, 0.2, zt(0, 0.2) + 0.012), 0.02, 0.036, "#C23440"),
                 rounded_cone((0.0, 0.2, zt(0, 0.2) + 0.012), (0.0, 0.16, zt(0, 0.16) + 0.012), 0.036, 0.03, "#C23440"), k=0.02)
    m.peca("gravata", union(laco, nozinho, k=0.015), mat=material(roughness=0.5), res=84, tris=800)
    # calculadora na asa
    ang = (-8, -28, 4)
    cx, cy, cz = 0.36, 0.2, 0.2
    m.peca("calculadora", rounded_box((cx, cy, cz), (0.14, 0.19, 0.04), 0.014, "#3E4A57", rot=ang), mat=M_PLASTICO, res=80, tris=600)
    tela = rounded_box((cx, cy + 0.058, cz + 0.003), (0.1, 0.045, 0.044), 0.008, "#A9DDB0").rotate(*ang, pivot=(cx, cy, cz))
    m.peca("calc_tela", tela, mat=M_PLASTICO, res=70, tris=250)
    btn = [sphere((cx - 0.034 + 0.034 * j, cy + 0.012 - 0.04 * i, cz + 0.022), 0.0125, "#F2C94C" if j < 2 else "#E07A5F")
           for i in range(3) for j in range(3)]
    m.peca("calc_botoes", union(*btn, k=0.0).rotate(*ang, pivot=(cx, cy, cz)), mat=M_PLASTICO, res=70, tris=500)
    _penas(m, b, "#C9A27A")


def _skin_noturna(m):
    b = partes(cor="#4B54A8", barriga="#8E98DB", disco="#C9CEF0", asa="#323A85", tufo="#323A85", pe="#F5C453",
               bico="#F5C453", rosa="#E9A0C8")
    m.corpo(montar_corpo(b), tris=7000)
    olhos_padrao(m, iris="#F5D26B", pupila="#0d0b24", base="#141238")
    ouro = "#F7DB7A"
    mat_o = material(roughness=0.35, emissive=(0.25, 0.2, 0.05))
    z0 = zt(0.0, 0.25) + 0.002
    lua = rounded_cylinder((0.0, 0.25, z0), 0.115, 0.03, 0.012, ouro, rot=(90, 0, 0)).sub(
        rounded_cylinder((0.065, 0.275, z0), 0.1, 0.1, 0.0, "#fff", rot=(90, 0, 0)), k=0.006)
    m.peca("lua", lua, mat=mat_o, res=90, tris=900)
    est = []
    for (x, y) in ((-0.16, 0.4), (0.17, 0.33), (-0.14, 0.12), (0.15, 0.13), (-0.2, 0.25)):
        est.append(_estrela((x, y, zt(x, y) + 0.004), 0.05, ouro, esp=0.016))
    m.peca("estrelas", union(*est, k=0.0), mat=mat_o, res=70, tris=700)
    ch = _estrela(head_pt(0, 66, 0.004), 0.045, ouro, esp=0.016).rotate(-24, 0, 0, pivot=head_pt(0, 66, 0.004))
    m.peca("estrela_cabeca", ch, mat=mat_o, res=60, tris=400)


def _skin_feiticeira(m):
    b = partes(cor="#7E5CA8", barriga="#C2AEE3", disco="#EFE7FA", asa="#5A3C86", tufo="#5A3C86", pe="#F2B33F",
               bico="#F2B33F", tufos=False)
    m.corpo(montar_corpo(b), tris=7000)
    olhos_padrao(m, r=0.088, iris="#7FD6C2", pupila="#140b24", base="#1d1030")
    # capa: casca ao redor do corpo, aberta na frente
    capa = _casaco(b, t=0.04, y0=0.04, y1=0.455, cor="#3F2273", mangas=False)
    corte = rounded_box((0, 0.17, 0.36), (0.11, 0.34, 0.14), 0.04, "#fff", rot=(-3, 0, 0))
    capa = capa.sub(corte, k=0.02)
    m.peca("capa", capa, mat=M_TECIDO, res=104, tris=3200)
    cs = []
    for sx, y in ((1, 0.3), (-1, 0.3), (1, 0.14), (-1, 0.15), (1, 0.4), (-1, 0.39)):
        x = sx * 0.2
        cs.append(_estrela((x, y, zt(x, y, 0.04) - 0.012), 0.042, "#F2C14E", esp=0.024).rotate(0, sx * 38, 0, pivot=(x, y, zt(x, y, 0.04) - 0.012)))
    m.peca("capa_estrelas", union(*cs, k=0.0), mat=M_OURO, res=80, tris=700)
    gola = torus((0, 0.445, -0.01), 0.245, 0.042, "#5B34A0", soft=0.03, rot=(-12, 0, 0))
    m.peca("gola", gola, mat=M_TECIDO, res=80, tris=700)
    zb = zt(0.0, 0.42, 0.04) + 0.0
    broche = union(sphere((0.0, 0.42, zb), 0.03, "#F2C14E"), sphere((0.0, 0.42, zb + 0.022), 0.014, "#7FD6C2"), k=0.004)
    m.peca("broche", broche, mat=M_OURO, res=60, tris=300)
    # chapéu pontudo: aba larga, copa torta, faixa dourada e fivela estrela
    aba = rounded_cylinder((0, 0.835, 0.03), 0.385, 0.026, 0.012, "#3A1F69", soft=0.02, rot=(-5, 0, 0))
    copa = union(rounded_cone((0, 0.84, 0.03), (0.0, 1.06, 0.02), 0.235, 0.14, "#4B2B86", soft=0.04),
                 rounded_cone((0.0, 1.06, 0.02), (0.06, 1.26, -0.09), 0.14, 0.03, "#4B2B86", soft=0.04), k=0.05)
    faixa = torus((0, 0.865, 0.028), 0.232, 0.024, "#F2C14E", soft=0.01, rot=(-5, 0, 0))
    chapeu = union(union(aba, copa, k=0.03), faixa, k=0.006)
    m.peca("chapeu", chapeu, mat=M_TECIDO, res=116, tris=3000)
    m.peca("chapeu_fivela", _estrela((0, 0.862, 0.268), 0.048, "#F2C14E", esp=0.018), mat=M_OURO, res=60, tris=400)
    # varinha
    m.peca("varinha", capsule((0.4, 0.17, 0.2), (0.47, 0.5, 0.27), 0.014, "#5A3A24"), mat=M_COURO, res=64, tris=300)
    ponta = union(sphere((0.472, 0.512, 0.272), 0.022, "#F7DD6B"), _estrela((0.472, 0.512, 0.272), 0.055, "#F7DD6B", esp=0.016), k=0.004)
    m.peca("varinha_estrela", ponta, mat=material(roughness=0.3, emissive=(0.35, 0.28, 0.05)), res=60, tris=500)


def _skin_neve(m):
    b = partes(cor="#EDF0F6", barriga="#FFFFFF", disco="#FFFFFF", asa="#C6CEDE", tufo="#C6CEDE", pe="#F5B04A",
               bico="#F5B04A", rosa="#F8B4BC")
    m.corpo(montar_corpo(b), tris=7000)
    olhos_padrao(m, iris="#7A5230", pupila="#14110f", base="#1e1713")
    spots = []
    for (az, el, r_, tipo) in ((-30, 70, 0.042, 'h'), (24, 74, 0.038, 'h'), (-62, 42, 0.038, 'h'), (64, 40, 0.042, 'h'),
                               (0, 82, 0.03, 'h'),
                               (-72, 2, 0.045, 't'), (-62, -32, 0.04, 't'), (74, 8, 0.045, 't'), (60, -30, 0.038, 't'),
                               (-40, -55, 0.036, 't'), (36, -56, 0.038, 't'), (-85, 30, 0.035, 't')):
        p = head_pt(az, el, 0.0) if tipo == 'h' else torso_pt(az, el, 0.0)
        spots.append(sphere(p, r_, "#47536A", soft=0.01))
    pintas = union(*spots, k=0.0)
    surf = union(b.torso, b.head, k=0.14).offset(0.004)
    pintas = _plano(intersect(pintas, surf, k=0.0), "#47536A")
    m.peca("pintas", pintas, mat=M_VINIL, res=130, tris=1500)
    # cachecol vermelho com ponta caindo
    vermelho, bco = "#D9424B", "#F6F1EA"
    volta = torus((0, 0.375, -0.012), 0.27, 0.058, vermelho, soft=0.03, rot=(-6, 0, 0))
    ex, ey = 0.12, 0.2
    ez = zt(ex, ey) + 0.02
    ponta = rounded_box((ex, ey, ez), (0.095, 0.22, 0.036), 0.016, vermelho, rot=(-6, 0, 6))
    cachecol = union(volta, ponta, k=0.03)
    m.peca("cachecol", cachecol, mat=M_TECIDO, res=108, tris=2600)
    rb = [rounded_box((ex - 0.004 * (k_ + 1), ey - 0.045 * (k_ - 0.5) * 0 + (0.03 if k_ else -0.03), ez + 0.004), (0.099, 0.02, 0.04), 0.009, bco, rot=(-6, 0, 6))
          for k_ in range(2)]
    m.peca("cachecol_listras", union(*rb, k=0.0), mat=M_TECIDO, res=80, tris=500)


SKINS = [
    {"id": "classico", "nome": "Coruja Sábia", "descricao": "Sabe que o segredo é guardar antes de gastar.",
     "personalidade": "fofo", "build": _skin_classico},
    {"id": "contadora", "nome": "Coruja Contadora", "descricao": "Fecha o balanço até no sono. Nenhum centavo escapa.",
     "personalidade": "nerd", "build": _skin_contadora},
    {"id": "noturna", "nome": "Coruja da Noite", "descricao": "Calma de madrugada: pensa duas vezes antes de comprar.",
     "personalidade": "calmo", "build": _skin_noturna},
    {"id": "feiticeira", "nome": "Coruja Feiticeira", "descricao": "Faz o dinheiro render com um toque de mágica.",
     "personalidade": "mistico", "build": _skin_feiticeira},
    {"id": "neve", "nome": "Coruja das Neves", "descricao": "Mantém o orçamento fresquinho e a reserva geladinha.",
     "personalidade": "fofo", "build": _skin_neve},
]
