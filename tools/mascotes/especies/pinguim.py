"""Espécie Pinguim (motor SDF): clássico, imperador, surfista, nerd e Noel.

Estilo vinil/Pop Mart: cabeça grande fundida ao corpo gordinho, barriga e rosto brancos,
nadadeiras e pés curtos com união suave. Roupas = offset da SDF do corpo (peças separadas).
"""
import math

import numpy as np

from sdf3d import (M_COURO, M_OURO, M_PLASTICO, M_TECIDO, M_VIDRO, M_VINIL, material, capsule, curve_tube, ellipsoid,
                   half_space, hexc, intersect, rounded_box, rounded_cone, rounded_cylinder, sphere, torus, tube, union)

ESPECIE = {"id": "pinguim", "nome": "Pinguim"}
USA_SDF = True

PRETO = "#2B3340"
PRETO_ASA = "#242B37"
BRANCO = "#F6F4EE"
LAR = "#FFA23E"
LAR_ESC = "#F08424"
ROSA = "#FF9FA8"
OURO = "#E6B73F"

HEAD_C = np.array([0.0, 0.645, 0.03])
HEAD_R = np.array([0.315, 0.285, 0.285])
TORSO_C = np.array([0.0, 0.28, -0.01])
TORSO_R = np.array([0.285, 0.265, 0.27])


def _pt(c, r, az, el, off=0.0):
    a, e = math.radians(az), math.radians(el)
    d = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])
    return tuple(c + (r + off) * d)


def head_pt(az, el, off=0.0):
    return _pt(HEAD_C, HEAD_R, az, el, off)


def torso_pt(az, el, off=0.0):
    return _pt(TORSO_C, TORSO_R, az, el, off)


def S(*a, **k):
    return sphere(*a, **k)


class Base:
    pass


def partes(cor=PRETO, bochechas=True, rosto=True):
    b = Base()
    torso = ellipsoid(TORSO_C, TORSO_R, cor, soft=0.1)
    # barriga branca (borda nítida: soft pequeno)
    barriga = ellipsoid((0, 0.255, 0.115), (0.205, 0.225, 0.2), BRANCO)
    torso = torso.tint(barriga, BRANCO, soft=0.012)
    b.torso = torso
    head = ellipsoid(HEAD_C, HEAD_R, cor, soft=0.1)
    if rosto:
        # máscara branca em duas lobos que sobem ao redor dos olhos
        lobos = union(ellipsoid((0.105, 0.625, 0.16), (0.155, 0.17, 0.17), BRANCO),
                      ellipsoid((-0.105, 0.625, 0.16), (0.155, 0.17, 0.17), BRANCO),
                      ellipsoid((0, 0.56, 0.17), (0.2, 0.12, 0.17), BRANCO), k=0.05)
        head = head.tint(lobos, BRANCO, soft=0.012)
    if bochechas:
        for sx in (1, -1):
            head = head.tint(S(head_pt(sx * 50, -10, 0.0), 0.05, ROSA), ROSA, soft=0.03, amount=0.85)
    b.head = head
    # nadadeiras
    b.asa_e = ellipsoid((0.295, 0.30, -0.01), (0.055, 0.16, 0.105), PRETO_ASA, soft=0.03, rot=(0, 0, 14))
    b.asa_d = ellipsoid((-0.295, 0.30, -0.01), (0.055, 0.16, 0.105), PRETO_ASA, soft=0.03, rot=(0, 0, -14))
    b.rabo = ellipsoid((0, 0.1, -0.265), (0.075, 0.05, 0.075), PRETO_ASA, soft=0.05, rot=(-20, 0, 0))
    # bico
    b.bico_sup = ellipsoid((0, 0.605, 0.3), (0.075, 0.034, 0.075), LAR, soft=0.03)
    b.bico_inf = ellipsoid((0, 0.575, 0.288), (0.06, 0.02, 0.058), LAR_ESC, soft=0.012)
    pes = []
    for sx in (1, -1):
        x = 0.12 * sx
        pes.append(capsule((x, 0.07, 0.03), (x, 0.03, 0.06), 0.05, LAR_ESC, soft=0.05))
        pes.append(ellipsoid((x, 0.024, 0.1), (0.085, 0.024, 0.105), LAR_ESC, soft=0.02))
        for dx in (-0.05, 0, 0.05):
            pes.append(ellipsoid((x + dx * sx, 0.022, 0.19 - abs(dx) * 0.4), (0.03, 0.021, 0.042), LAR_ESC, soft=0.02))
    b.pes = union(*pes, k=0.022)
    return b


def montar_corpo(b, extras=()):
    s = union(b.torso, b.head, k=0.13)
    s = union(s, b.asa_e, b.asa_d, k=0.03)
    s = union(s, b.rabo, k=0.05)
    s = union(s, b.pes, k=0.035)
    s = union(s, b.bico_sup, k=0.03)
    s = union(s, b.bico_inf, k=0.012)
    for e in extras:
        s = union(s, e)
    return s


def olhos_padrao(m, r=0.058, **kw):
    x, y, z = head_pt(23, 10, -0.03)
    m.olhos(x, y, z, r, **kw)
    return x, y, z


def _casaco(b, t=0.024, y0=0.10, y1=0.43, cor="#888888", manga_y=None, mangas=True):
    regiao = intersect(half_space((0, -1, 0), (0, y0, 0)), half_space((0, 1, 0), (0, y1, 0)))
    casco = intersect(b.torso.offset(t), regiao, k=0.02)
    ms = []
    if mangas and manga_y is not None:
        for asa in (b.asa_e, b.asa_d):
            ms.append(intersect(asa.offset(t * 0.9), half_space((0, -1, 0), (0, manga_y, 0)), k=0.015))
    s = union(casco, *ms, k=0.03)
    return s.recolor(lambda p, c: np.broadcast_to(hexc(cor), c.shape).copy())


def _skin_classico(m):
    b = partes()
    m.corpo(montar_corpo(b), tris=10500)
    olhos_padrao(m)


def _skin_imperador(m):
    b = partes()
    corpo = montar_corpo(b)
    # mancha amarela de imperador nos lados do rosto/pescoço
    for sx in (1, -1):
        corpo = corpo.tint(ellipsoid(head_pt(sx * 68, -12, 0.0), (0.06, 0.1, 0.1), "#fff"), "#F6C95A", soft=0.035, amount=1.0)
    m.corpo(corpo, tris=7000)
    olhos_padrao(m)
    # capa vermelha nas costas
    regiao = intersect(intersect(half_space((0, -1, 0), (0, 0.07, 0)), half_space((0, 1, 0), (0, 0.45, 0))),
                       half_space((0, 0, 1), (0, 0, 0.02)))
    capa = intersect(b.torso.offset(0.055), regiao, k=0.015)
    capa = capa.recolor(lambda p, c: np.where((p[:, 1] < 0.115)[:, None], hexc("#F2E8D0"), hexc("#B8242E")).astype(np.float32))
    capa = capa.sub(b.torso.offset(0.02), k=0.004)
    m.peca("capa", capa, mat=M_TECIDO, res=96, tris=2000)
    # colar dourado + fecho
    m.peca("colar", torus((0, 0.47, 0.0), 0.248, 0.048, OURO, soft=0.02, rot=(-8, 0, 0)), mat=M_OURO, res=90, tris=900)
    m.peca("fecho", S((0, 0.44, 0.262), 0.036, OURO), mat=M_OURO, res=60, tris=300)
    # coroa
    aro = rounded_cylinder((0, 0.945, 0.03), 0.19, 0.06, 0.02, OURO, soft=0.02)
    picos = []
    gemas = []
    for i in range(5):
        a = math.radians(-72 + i * 36 + 0.0)
        x, z = 0.185 * math.sin(a), 0.03 + 0.185 * math.cos(a)
        h = 0.115 if i % 2 == 0 else 0.085
        picos.append(rounded_cone((x, 0.955, z), (x, 0.955 + h, z), 0.04, 0.014, OURO, soft=0.02))
        gemas.append(S((x, 0.955 + h + 0.012, z), 0.017, "#C23A4B"))
    coroa = union(aro, *picos, k=0.02)
    m.peca("coroa", coroa, mat=M_OURO, res=110, tris=2200)
    m.peca("coroa_gemas", union(*gemas, k=0.0), mat=M_PLASTICO, res=60, tris=500)


def _skin_surfista(m):
    b = partes()
    m.corpo(montar_corpo(b), tris=7000)
    olhos_padrao(m, r=0.055)
    # óculos escuros: lentes escuras translúcidas + armação
    lentes, arm = [], []
    for sx in (1, -1):
        ex, ey, ez = head_pt(sx * 23, 10, 0.012)
        arm.append(torus((ex, ey, ez), 0.075, 0.013, "#1D2330", soft=0.01, rot=(90, sx * 23, 0)))
        lentes.append(rounded_cylinder((ex, ey, ez), 0.073, 0.012, 0.005, "#202733", rot=(90, sx * 23, 0)))
    arm.append(capsule(head_pt(7, 11, 0.018), head_pt(-7, 11, 0.018), 0.011, "#1D2330"))
    for sx in (1, -1):
        arm.append(capsule(head_pt(sx * 36, 10, 0.012), head_pt(sx * 80, 6, 0.01), 0.009, "#1D2330"))
    m.peca("oculos_armacao", union(*arm, k=0.008), mat=M_PLASTICO, res=100, tris=1500)
    m.peca("oculos_lentes", union(*lentes, k=0.0), mat=material("#1C2B3A", alpha=0.62, roughness=0.08), res=70, tris=500)
    # bermuda florida
    regiao = intersect(half_space((0, -1, 0), (0, 0.075, 0)), half_space((0, 1, 0), (0, 0.235, 0)))
    bermuda = intersect(b.torso.offset(0.026), regiao, k=0.02).recolor(lambda p, c: np.broadcast_to(hexc("#2FA3B0"), c.shape).copy())
    cos = torus((0, 0.235, -0.01), 0.288, 0.016, "#F4F0E2", soft=0.01, rot=(0, 0, 0))
    m.peca("bermuda", bermuda, mat=M_TECIDO, res=100, tris=2000)
    m.peca("bermuda_cos", cos, mat=M_TECIDO, res=96, tris=700)
    # flores como discos (geometria sobre a bermuda)
    pet = []
    for az, y_, cor in ((18, 0.17, "#FF7E8B"), (-32, 0.20, "#FFD257"), (58, 0.185, "#FFD257"), (-68, 0.16, "#FF7E8B"), (-8, 0.11, "#FFD257"), (40, 0.11, "#FF7E8B")):
        a = math.radians(az)
        px, pz = 0.31 * math.sin(a), -0.01 + 0.3 * math.cos(a)
        pet.append(intersect(S((px, y_, pz), 0.036, cor), bermuda.offset(0.006)))
    # cores diferentes por flor: peças amarela e rosa
    rosa = union(*[x for x, cc in zip(pet, ("r", "y", "y", "r", "y", "r")) if cc == "r"], k=0.0).recolor(lambda p, c: np.broadcast_to(hexc("#FF7E8B"), c.shape).copy())
    amar = union(*[x for x, cc in zip(pet, ("r", "y", "y", "r", "y", "r")) if cc == "y"], k=0.0).recolor(lambda p, c: np.broadcast_to(hexc("#FFD257"), c.shape).copy())
    m.peca("flores_rosa", rosa, mat=M_TECIDO, res=96, tris=500)
    m.peca("flores_amarela", amar, mat=M_TECIDO, res=96, tris=500)
    # prancha de surfe nas costas
    pc, pr = (0.07, 0.42, -0.31), (-6, 0, 16)
    prancha = ellipsoid(pc, (0.115, 0.4, 0.035), "#FF7A4D", soft=0.03, rot=pr)
    m.peca("prancha", prancha, mat=M_PLASTICO, res=110, tris=1500)
    listra = intersect(ellipsoid(pc, (0.114, 0.4, 0.0355), "#F6F0DE", rot=pr).offset(0.003),
                       rounded_box(pc, (0.5, 0.05, 0.5), 0.004, "#F6F0DE", rot=pr).move(0.03, 0.06, 0.0))
    m.peca("prancha_listra", listra, mat=M_PLASTICO, res=110, tris=500)
    quilha = rounded_box((0.0, 0.09, -0.285), (0.012, 0.08, 0.06), 0.005, "#F6F0DE", rot=pr)
    m.peca("prancha_quilha", quilha, mat=M_PLASTICO, res=60, tris=200)


def _skin_nerd(m):
    b = partes()
    m.corpo(montar_corpo(b), tris=7000)
    olhos_padrao(m, r=0.052)
    # óculos grandes de aro grosso
    arm, vid = [], []
    for sx in (1, -1):
        ex, ey, ez = head_pt(sx * 23, 10, 0.02)
        arm.append(torus((ex, ey, ez), 0.078, 0.013, "#2A2F3A", soft=0.01, rot=(90, sx * 23, 0)))
        vid.append(rounded_cylinder((ex, ey, ez), 0.076, 0.008, 0.003, "#DCEFF7", rot=(90, sx * 23, 0)))
    arm.append(capsule(head_pt(6, 11, 0.025), head_pt(-6, 11, 0.025), 0.009, "#2A2F3A"))
    for sx in (1, -1):
        arm.append(capsule(head_pt(sx * 37, 10, 0.015), head_pt(sx * 80, 7, 0.01), 0.008, "#2A2F3A"))
    m.peca("oculos", union(*arm, k=0.006), mat=M_PLASTICO, res=100, tris=1400)
    m.peca("oculos_vidro", union(*vid, k=0.0), mat=M_VIDRO, res=70, tris=400)
    # gravata vermelha
    gravata = union(rounded_cone((0.0, 0.455, 0.255), (0.004, 0.425, 0.28), 0.026, 0.022, "#B5303A"),
                    rounded_cone((0.004, 0.425, 0.28), (0.008, 0.27, 0.285), 0.028, 0.042, "#B5303A"), k=0.02)
    m.peca("gravata", gravata, mat=material(roughness=0.5), res=80, tris=700)
    # colarinho branco
    gola = union(rounded_box((0.06, 0.465, 0.245), (0.1, 0.05, 0.03), 0.012, "#F6F4EE", rot=(20, 15, -20)),
                 rounded_box((-0.06, 0.465, 0.245), (0.1, 0.05, 0.03), 0.012, "#F6F4EE", rot=(20, -15, 20)), k=0.01)
    m.peca("gola", gola, mat=M_TECIDO, res=70, tris=500)
    # protetor de bolso com canetas
    bolso = rounded_box((-0.12, 0.33, 0.255), (0.1, 0.12, 0.022), 0.01, "#EDEAE0", rot=(-8, -22, 0))
    m.peca("bolso", bolso, mat=M_TECIDO, res=70, tris=500)
    canetas = union(capsule((-0.145, 0.34, 0.27), (-0.147, 0.385, 0.268), 0.0085, "#D84C4C"),
                    capsule((-0.12, 0.34, 0.272), (-0.12, 0.39, 0.27), 0.0085, "#3C73C9"), k=0.0)
    m.peca("canetas", canetas, mat=M_PLASTICO, res=64, tris=350)
    # calculadora na nadadeira esquerda
    calc = rounded_box((0.36, 0.2, 0.15), (0.09, 0.13, 0.18), 0.015, "#3F4A5A", rot=(10, 0, 0))
    m.peca("calculadora", calc, mat=M_PLASTICO, res=80, tris=800)
    tela = rounded_box((0.36, 0.212, 0.2), (0.07, 0.04, 0.012), 0.004, "#A9D9B5", rot=(10, 0, 0)).move(0.0, 0.015, 0.045)
    m.peca("calc_tela", tela, mat=M_PLASTICO, res=64, tris=200)


def _skin_natal(m):
    b = partes()
    m.corpo(montar_corpo(b), tris=7000)
    olhos_padrao(m)
    # gorro vermelho de Noel com faixa de pelúcia e pompom
    gorro = ellipsoid((0, 0.93, 0.0), (0.285, 0.2, 0.285), "#C8323A", soft=0.04, rot=(-6, 0, 0))
    gorro = intersect(gorro, half_space((0, -1, 0), (0, 0.86, 0)), k=0.01)
    ponta = curve_tube((0, 1.0, -0.02), (-0.06, 1.15, -0.1), (-0.17, 1.14, -0.17), 0.12, 0.04, "#C8323A", soft=0.03)
    gorro = union(gorro, ponta, k=0.05)
    m.peca("gorro", gorro, mat=M_TECIDO, res=104, tris=2200)
    faixa = torus((0, 0.875, 0.0), 0.27, 0.05, "#F6F2E8", soft=0.03, rot=(-6, 0, 0))
    m.peca("gorro_faixa", faixa, mat=M_TECIDO, res=96, tris=1200)
    m.peca("pompom", S((-0.18, 1.14, -0.18), 0.06, "#F6F2E8"), mat=M_TECIDO, res=64, tris=500)
    # cachecol listrado
    base = torus((0, 0.475, 0.0), 0.245, 0.062, "#2F7A4B", soft=0.03, rot=(-8, 0, 0))
    ponta_c = rounded_box((0.11, 0.33, 0.265), (0.1, 0.24, 0.036), 0.016, "#2F7A4B", rot=(0, 0, -8))
    m.peca("cachecol", union(base, ponta_c, k=0.025), mat=M_TECIDO, res=104, tris=1900)
    lst = union(torus((0, 0.475, 0.0), 0.2485, 0.067, "#C8323A", soft=0.01, rot=(-8, 0, 0)).move(0, 0.0, 0.0), k=0.0)
    lst = intersect(lst, union(rounded_cylinder((0, 0.495, 0.0), 0.5, 0.022, 0.004, "#C8323A", rot=(-8, 0, 0)),
                              rounded_cylinder((0, 0.452, 0.0), 0.5, 0.022, 0.004, "#C8323A", rot=(-8, 0, 0)), k=0.0))
    m.peca("cachecol_listras", lst, mat=M_TECIDO, res=104, tris=1000)
    m.peca("cachecol_ponta_listras", rounded_box((0.1155, 0.29, 0.27), (0.104, 0.03, 0.04), 0.012, "#C8323A", rot=(0, 0, -8)), mat=M_TECIDO, res=64, tris=300)


SKINS = [
    {"id": "classico", "nome": "Pinguim", "personalidade": "fofo", "build": _skin_classico,
     "descricao": "Guarda cada moedinha no gelo para o dia de chuva."},
    {"id": "imperador", "nome": "Pinguim Imperador", "personalidade": "nobre", "build": _skin_imperador,
     "descricao": "Reina sobre o orçamento com coroa de ouro e pulso firme."},
    {"id": "surfista", "nome": "Pinguim Surfista", "personalidade": "descolado", "build": _skin_surfista,
     "descricao": "Pega onda, mas nunca deixa o saldo afundar."},
    {"id": "nerd", "nome": "Pinguim Nerd", "personalidade": "nerd", "build": _skin_nerd,
     "descricao": "Calcula juros compostos até no sono."},
    {"id": "natal", "nome": "Pinguim Noel", "personalidade": "festivo", "build": _skin_natal,
     "descricao": "Lembra que presente bom cabe no orçamento."},
]
