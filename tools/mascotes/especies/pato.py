"""Espécie Pato (motor SDF): clássico, detetive, psicopato, jason, pirata e ricaço.

Estilo vinil/Pop Mart: cabeça grande fundida ao corpo, bico que nasce da cabeça, bochechas,
asinhas e patas com união suave. Roupas = offset da SDF do corpo (peças separadas).
"""
import math

import numpy as np

from sdf3d import (M_COURO, M_OURO, M_PLASTICO, M_TECIDO, M_VIDRO, M_VINIL, M_PRATA, material, capsule, curve_tube, ellipsoid,
                   half_space, hexc, intersect, mix, rounded_box, rounded_cone, rounded_cylinder, sphere, torus, tube, union, vgrad)

ESPECIE = {"id": "pato", "nome": "Pato"}
USA_SDF = True

# paleta pensada (nada de cores puras)
AM = "#FFD54B"       # corpo
AM_BELLY = "#FFE681"
AM_ASA = "#F2B92B"
LAR = "#FF9A3D"      # bico
LAR_ESC = "#F07E26"  # bico inferior / pés
ROSA = "#FF9FA8"
TINTA = "#16161d"

HEAD_C = np.array([0.0, 0.635, 0.045])
HEAD_R = np.array([0.31, 0.275, 0.285])
TORSO_C = np.array([0.0, 0.275, -0.01])
TORSO_R = np.array([0.275, 0.245, 0.28])


def head_pt(az, el, off=0.0):
    """Ponto na superfície da cabeça. az: graus a partir de +Z em direção a +X; el: graus para cima."""
    a, e = math.radians(az), math.radians(el)
    d = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])
    return tuple(HEAD_C + (HEAD_R + off) * d)


def torso_pt(az, el, off=0.0):
    a, e = math.radians(az), math.radians(el)
    d = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])
    return tuple(TORSO_C + (TORSO_R + off) * d)


def S(*a, **k):
    return sphere(*a, **k)


# ---------------------------------------------------------------------------
# corpo base
# ---------------------------------------------------------------------------
class Base:
    pass


def partes(cor=AM, belly=AM_BELLY, asa=AM_ASA, bico=LAR, bico_baixo=LAR_ESC, pes=LAR_ESC, asa_e=None, topete=True,
           bico_inferior=None, bochechas=True, mostrar_barriga=True):
    b = Base()
    torso = ellipsoid(TORSO_C, TORSO_R, cor, soft=0.1)
    if mostrar_barriga:
        torso = torso.tint(ellipsoid((0, 0.235, 0.17), (0.20, 0.19, 0.17), belly), belly, soft=0.07)
    b.torso = torso
    head = ellipsoid(HEAD_C, HEAD_R, cor, soft=0.1)
    if bochechas:
        for sx in (1, -1):
            cx, cy, cz = head_pt(sx * 52, -8, -0.012)
            head = head.union(ellipsoid((cx, cy, cz), (0.062, 0.055, 0.05), cor, soft=0.05, rot=(0, sx * 40, 0)), k=0.05)
            head = head.tint(S(head_pt(sx * 56, -9, 0.0), 0.058, ROSA), ROSA, soft=0.03, amount=0.85)
    b.head = head
    # asas (lóbulos saem do corpo)
    pose_e = asa_e or dict(c=(0.265, 0.30, -0.015), rot=(10, 0, 9))
    asa_d = ellipsoid((-0.265, 0.30, -0.015), (0.054, 0.15, 0.115), asa, soft=0.03, rot=(10, 0, -9))
    asa_esq = ellipsoid(pose_e["c"], (0.054, 0.15, 0.115), asa, soft=0.03, rot=pose_e["rot"])
    b.asa_e, b.asa_d = asa_esq, asa_d
    # rabinho
    b.rabo = rounded_cone((0, 0.255, -0.255), (0, 0.375, -0.395), 0.085, 0.026, cor, soft=0.06)
    # bico
    b.bico_sup = ellipsoid((0, 0.604, 0.293), (0.122, 0.043, 0.098), bico, soft=0.035)
    b.bico_sup = b.bico_sup.tint(S((0.035, 0.625, 0.372), 0.008, "#C85F1D"), "#C85F1D", soft=0.006)
    b.bico_sup = b.bico_sup.tint(S((-0.035, 0.625, 0.372), 0.008, "#C85F1D"), "#C85F1D", soft=0.006)
    b.bico_inf = bico_inferior or ellipsoid((0, 0.560, 0.277), (0.102, 0.030, 0.082), bico_baixo, soft=0.012)
    # pés
    pes_l = []
    for sx in (1, -1):
        x = 0.115 * sx
        pes_l.append(capsule((x, 0.085, 0.02), (x, 0.03, 0.05), 0.048, pes, soft=0.05))
        pes_l.append(ellipsoid((x, 0.024, 0.085), (0.083, 0.024, 0.098), pes, soft=0.02))
        for dx in (-0.048, 0, 0.048):
            pes_l.append(ellipsoid((x + dx * sx, 0.022, 0.172 - abs(dx) * 0.45), (0.030, 0.021, 0.042), pes, soft=0.02))
    b.pes = union(*pes_l, k=0.022)
    # topete
    b.topete = curve_tube((0, 0.88, 0.05), (0, 0.985, 0.075), (0, 1.0, -0.005), 0.03, 0.009, cor, soft=0.04) if topete else None
    return b


def montar_corpo(b, extras=(), com_bico=True, com_topete=True):
    s = union(b.torso, b.head, k=0.13)
    s = union(s, b.asa_e, b.asa_d, k=0.03)
    s = union(s, b.rabo, k=0.05)
    s = union(s, b.pes, k=0.035)
    if com_bico:
        s = union(s, b.bico_sup, k=0.035)
        s = union(s, b.bico_inf, k=0.012)
    if com_topete and b.topete is not None:
        s = union(s, b.topete, k=0.03)
    for e in extras:
        s = union(s, e)
    return s


def olhos_padrao(m, r=0.06, **kw):
    x, y, z = head_pt(24, 9, -0.03)
    m.olhos(x, y, z, r, **kw)
    return x, y, z


# ---------------------------------------------------------------------------
# skins
# ---------------------------------------------------------------------------
def _skin_classico(m):
    b = partes()
    m.corpo(montar_corpo(b), tris=9000)
    olhos_padrao(m)


# --- roupas que envolvem o corpo ---
def _casaco(b, t=0.024, y0=0.10, y1=0.43, cor="#C9B48A", cor_fn=None, manga_y=0.235):
    torso = b.torso
    regiao = intersect(half_space((0, -1, 0), (0, y0, 0)), half_space((0, 1, 0), (0, y1, 0)))
    casco = intersect(torso.offset(t), regiao, k=0.02)
    mangas = []
    for asa in (b.asa_e, b.asa_d):
        mangas.append(intersect(asa.offset(t * 0.9), half_space((0, -1, 0), (0, manga_y, 0)), k=0.015))
    s = union(casco, *mangas, k=0.03)
    if cor_fn is not None:
        return s.recolor(cor_fn)
    return s.recolor(lambda p, c: np.broadcast_to(hexc(cor), c.shape).copy())


def _tweed(p, base, var=0.09):
    n = np.sin(p[:, 0] * 95) * np.sin(p[:, 2] * 95) + np.sin((p[:, 0] + p[:, 1]) * 70)
    f = 1 + var * np.clip(n, -1, 1)[:, None]
    return np.clip(hexc(base) * f, 0, 1)


def _skin_detetive(m):
    b = partes(asa_e=dict(c=(0.285, 0.345, 0.085), rot=(58, 0, 38)))
    m.corpo(montar_corpo(b), tris=6800)
    olhos_padrao(m, r=0.058, diverge=0.05)
    # trench coat bege, gola alta, cinto de couro
    bege = "#B89A62"
    casaco = _casaco(b, t=0.026, y0=0.095, y1=0.44, cor=bege, manga_y=0.24)
    gola = union(torus((0, 0.435, -0.01), 0.205, 0.045, "#A68A57", soft=0.04, rot=(-12, 0, 0)),
                 rounded_box((0.085, 0.43, 0.215), (0.12, 0.07, 0.05), 0.02, "#A68A57", rot=(30, 20, 20)),
                 rounded_box((-0.085, 0.43, 0.215), (0.12, 0.07, 0.05), 0.02, "#A68A57", rot=(30, -20, -20)), k=0.02)
    m.peca("casaco", union(casaco, gola, k=0.03), mat=M_TECIDO, res=96, tris=3000)
    cinto = torus((0, 0.205, -0.01), 0.298, 0.021, "#4E3220", soft=0.01)
    fivela = rounded_box((0, 0.205, 0.292), (0.07, 0.05, 0.02), 0.009, "#D9B24A")
    m.peca("cinto", cinto, mat=M_COURO, res=96, tris=800)
    m.peca("fivela", fivela, mat=M_OURO, res=64, tris=250)
    botoes = union(*[sphere((0.04 * sx, 0.285 + 0.06 * i, 0.292 - 0.01 * i), 0.012, "#C9A24A") for i in range(2) for sx in (1, -1)], k=0.0)
    m.peca("botoes", botoes, mat=M_OURO, res=64, tris=350)
    # boina de tweed (flat cap) com aba
    topo = ellipsoid((0, 0.895, 0.035), (0.315, 0.115, 0.30), "#7A5638", soft=0.05, rot=(-4, 0, 0))
    banda = torus((0, 0.845, 0.035), 0.295, 0.022, "#4B3320", soft=0.02, rot=(-4, 0, 0))
    aba = rounded_box((0, 0.845, 0.315), (0.19, 0.022, 0.12), 0.011, "#5F4129", soft=0.02, rot=(-16, 0, 0))
    botao = sphere((0, 1.008, 0.03), 0.02, "#4B3320")
    chapeu = union(topo, banda, aba, botao, k=0.02).recolor(lambda p, c: np.where(
        (c[:, 0:1] > 0.4) & (c[:, 0:1] < 0.6), _tweed(p, "#7C5A3B"), c))
    m.peca("chapeu", chapeu, mat=M_TECIDO, res=100, tris=2000)
    # cachimbo no canto do bico
    haste = capsule((0.075, 0.553, 0.31), (0.17, 0.53, 0.365), 0.014, "#3B2616")
    fornilho = union(rounded_cylinder((0.185, 0.575, 0.38), 0.04, 0.075, 0.018, "#4A2F1B"),
                     torus((0.185, 0.607, 0.38), 0.036, 0.008, "#2B1A0F"), k=0.01)
    fornilho = fornilho.tint(sphere((0.185, 0.612, 0.38), 0.026, "#E2572B"), "#2a1409", soft=0.01)
    m.peca("cachimbo", union(haste, fornilho, k=0.02), mat=M_COURO, res=72, tris=700)
    # lupa
    cx, cy, cz = 0.39, 0.52, 0.32
    aro = torus((cx, cy, cz), 0.088, 0.0165, "#D8AE4C", soft=0.01, rot=(90, 0, 0))
    m.peca("lupa_aro", aro, mat=M_OURO, res=80, tris=700)
    cabo = capsule((0.33, 0.37, 0.19), (cx - 0.012, cy - 0.095, cz - 0.01), 0.017, "#5A3A22")
    m.peca("lupa_cabo", cabo, mat=M_COURO, res=64, tris=300)
    vidro = rounded_cylinder((cx, cy, cz), 0.088, 0.012, 0.005, "#CFE8F5", rot=(90, 0, 0))
    m.peca("lupa_vidro", vidro, mat=M_VIDRO, res=70, tris=400)


def _skin_psicopato(m):
    ferro = "#23232B"
    bico_baixo = rounded_cone((0, 0.548, 0.225), (0, 0.528, 0.33), 0.052, 0.03, LAR_ESC, soft=0.012)
    bico_baixo = bico_baixo.rotate(-34, 5, 4, pivot=(0, 0.575, 0.2))
    b = partes(cor=AM, bico_inferior=bico_baixo, bochechas=False, topete=False)
    corpo = montar_corpo(b, com_topete=False)
    # boca aberta: interior escuro + olheiras + cicatriz + respingos
    boca = ellipsoid((0, 0.555, 0.30), (0.085, 0.036, 0.075), "#3A0D14", soft=0.01)
    corpo = union(corpo, boca, k=0.0)
    for sx in (1, -1):
        corpo = corpo.tint(S(head_pt(sx * 24, 3, -0.02), 0.078, "#6B5A8C"), "#8C7AA8", soft=0.035, amount=0.55)
    cic = capsule(head_pt(14, 36, -0.006), head_pt(37, -4, -0.006), 0.0075, "#EFA0A0", soft=0.008)
    corpo = union(corpo, cic, k=0.006)
    corpo = corpo.tint(S(head_pt(-40, 4, 0.0), 0.028, "#B3141F"), "#B3141F", soft=0.012)
    m.corpo(corpo, tris=6800)
    x, y, z = head_pt(24, 9, -0.02)
    m.olho("e", (x, y, z), 0.068, look=(0.1, -0.03, 1), layers=[(9, "#0F0F10"), (22, "#C9D96A")], base="#F6F2E6",
           highlights=((-0.28, 0.3, 0.12),), mat=M_PLASTICO, rings=16)
    m.olho("d", (-x, y, z), 0.068, look=(-0.1, -0.03, 1), layers=[(9, "#0F0F10"), (22, "#C9D96A")], base="#F6F2E6",
           highlights=((0.28, 0.3, 0.12),), mat=M_PLASTICO, rings=16)
    sobr = []
    for sx in (1, -1):
        a = head_pt(sx * 40, 32, 0.012)
        c = head_pt(sx * 9, 24, 0.012)
        sobr.append(capsule(a, c, 0.017, "#17171C", soft=0.01, r2=0.011))
    m.peca("sobrancelhas", union(*sobr, k=0.01), mat=M_VINIL, res=64, tris=400)
    esp = []
    for az, el, h, tilt in ((0, 60, 0.12, 0), (22, 55, 0.10, 20), (-22, 55, 0.10, -20), (42, 44, 0.085, 35), (-42, 44, 0.085, -35), (0, 40, 0.10, 0)):
        base_p = np.array(head_pt(az, el, -0.015))
        direc = np.array([math.sin(math.radians(tilt)) * 0.7, 1.0, -0.15 + 0.2 * math.cos(math.radians(az))])
        direc = direc / np.linalg.norm(direc)
        esp.append(rounded_cone(tuple(base_p), tuple(base_p + direc * h * 1.5), 0.032, 0.007, "#24242C", soft=0.015))
    m.peca("cabelo", union(*esp, k=0.02), mat=M_VINIL, res=80, tris=900)
    # terno preto aberto sobre camisa branca; gravata vermelha torta
    terno = _casaco(b, t=0.024, y0=0.1, y1=0.425, cor=ferro, manga_y=0.235)
    terno = terno.sub(rounded_box((0, 0.30, 0.31), (0.1, 0.30, 0.1), 0.02, "#fff", rot=(-6, 0, 0)), k=0.015)
    terno = terno.tint(S(torso_pt(-30, 5, 0.02), 0.04, "#8E1119"), "#8E1119", soft=0.02).tint(S(torso_pt(15, -20, 0.02), 0.03, "#8E1119"), "#8E1119", soft=0.015)
    m.peca("terno", terno, mat=M_TECIDO, res=100, tris=3000)
    camisa = rounded_box((0, 0.285, 0.262), (0.115, 0.29, 0.04), 0.018, "#F1EEE6", rot=(-6, 0, 0))
    m.peca("camisa", camisa, mat=M_TECIDO, res=72, tris=450)
    gravata = union(rounded_cone((0.004, 0.395, 0.29), (0.012, 0.35, 0.31), 0.024, 0.02, "#C41E2E"),
                    rounded_cone((0.012, 0.35, 0.31), (0.02, 0.19, 0.318), 0.026, 0.038, "#C41E2E"), k=0.02).rotate(0, 0, -5, pivot=(0, 0.4, 0.3))
    m.peca("gravata", gravata, mat=material(roughness=0.5), res=80, tris=600)
    dentes = []
    for t in np.linspace(-64, 64, 9):
        a = math.radians(t)
        x, z = 0.112 * math.sin(a), 0.296 + 0.098 * math.cos(a)
        alt = 0.034 if abs(t) < 30 else 0.026
        dentes.append(rounded_cone((x, 0.566, z - 0.006), (x, 0.566 - alt, z - 0.004), 0.0085, 0.0035, "#FBF8EE", soft=0.004))
    for t in np.linspace(-44, 44, 6):
        a = math.radians(t)
        x, z = 0.098 * math.sin(a), 0.30 + 0.088 * math.cos(a)
        dentes.append(rounded_cone((x, 0.533, z - 0.006), (x, 0.558, z - 0.01), 0.0075, 0.003, "#FBF8EE", soft=0.004))
    m.peca("dentes", union(*dentes, k=0.0), mat=M_PLASTICO, res=90, tris=700)


def _skin_jason(m):
    b = partes(cor=AM, bochechas=False, topete=False)
    m.corpo(montar_corpo(b, com_topete=False), tris=6800)
    x, y, z = head_pt(24, 9, -0.03)
    m.olhos(x, y, z, 0.056, highlights=((-0.3, 0.3, 0.14),))
    # máscara de hóquei original moldada ao rosto (offset da cabeça, recortada em oval)
    cabeca = ellipsoid(HEAD_C, HEAD_R, "#F4F1E6", soft=0.1)
    oval = intersect(ellipsoid((0, 0.665, 0.0), (0.245, 0.245, 3.0), "#fff"), half_space((0, 0, -1), (0, 0, 0.06)), k=0.01)
    casca = intersect(cabeca.offset(0.022), oval, k=0.014)
    abertura_bico = ellipsoid((0, 0.572, 0.33), (0.118, 0.046, 0.12), "#fff")
    casca = casca.sub(abertura_bico, k=0.01, inside="#1A1A1E")
    for sx in (1, -1):
        ex, ey, ez = head_pt(sx * 24, 11, 0.0)
        casca = casca.sub(ellipsoid((ex, ey, ez), (0.064, 0.067, 0.05), "#fff", rot=(0, sx * 25, 0)), k=0.008, inside="#1A1A1E")
    furos = []
    for sx in (1, -1):
        for az, el in ((34, -10), (41, -10), (48, -10), (35, -19), (42, -19), (49, -19), (40, -28)):
            furos.append(S(head_pt(sx * az, el, 0.026), 0.0125, "#fff"))
    for az, el in ((-9, 70), (0, 72), (9, 70), (-5, 62), (5, 62)):
        furos.append(S(head_pt(az, el, 0.026), 0.0115, "#fff"))
    for f in furos:
        casca = casca.sub(f, k=0.003, inside="#1A1A1E")
    nerv = curve_tube(head_pt(0, 68, 0.02), head_pt(0, 46, 0.03), head_pt(0, 28, 0.027), 0.011, 0.011, "#F4F1E6", soft=0.01)
    arcos = []
    for sx in (1, -1):
        arcos.append(curve_tube(head_pt(sx * 12, 54, 0.02), head_pt(sx * 40, 44, 0.033), head_pt(sx * 50, 14, 0.024), 0.0095, 0.0095, "#F4F1E6", soft=0.01))
    casca = union(casca, nerv, *arcos, k=0.01)
    m.peca("mascara", casca, mat=M_PLASTICO, res=124, tris=3300)
    # marcas vermelhas/pretas em peça própria (geometria nítida, sem borrar a cor)
    red = "#C4262E"
    marcas = []
    for sx in (1, -1):
        marcas.append(capsule(head_pt(sx * 14, 60, 0.03), head_pt(sx * 30, 49, 0.03), 0.0115, red))
    marcas.append(capsule(head_pt(-8, 66, 0.03), head_pt(0, 54, 0.03), 0.0125, red))
    marcas.append(capsule(head_pt(0, 54, 0.03), head_pt(8, 66, 0.03), 0.0125, red))
    for k_ in range(3):
        marcas.append(capsule(head_pt(-30 - 5 * k_, 8 - 3 * k_, 0.03), head_pt(-38 - 5 * k_, -8 - 3 * k_, 0.03), 0.0095, red))
    marc = union(*marcas, k=0.0)
    marc = intersect(marc, cabeca.offset(0.0268))
    m.peca("marcas", marc, mat=M_PLASTICO, res=110, tris=700)
    # tira de borracha preta abraçando a cabeça (offset fino da cabeça em faixa)
    faixa = intersect(ellipsoid(HEAD_C, HEAD_R, "#1D1D22").offset(0.012), intersect(half_space((0, 1, 0), (0, 0.735, 0)), half_space((0, -1, 0), (0, 0.70, 0))), k=0.004)
    faixa = faixa.recolor(lambda p, c: np.broadcast_to(hexc("#1D1D22"), c.shape).copy())
    m.peca("tira", faixa, mat=M_VINIL, res=100, tris=1100)
    # jaqueta de trabalho rasgada, verde-oliva
    jaqueta = _casaco(b, t=0.026, y0=0.105, y1=0.44, cor="#55633A", manga_y=0.20)
    for i in range(9):
        ang = i * 40 - 160
        jaqueta = jaqueta.sub(S(torso_pt(ang, -62, 0.0), 0.028 + 0.01 * (i % 3), "#fff"), k=0.012)
    for (az, el, r_) in ((-20, 10, 0.05), (30, -15, 0.04), (70, 5, 0.04), (-60, -10, 0.045)):
        jaqueta = jaqueta.tint(S(torso_pt(az, el, 0.0), r_, "#33281A"), "#33281A", soft=0.04, amount=0.7)
    jaqueta = jaqueta.tint(S(torso_pt(0, 22, 0.02), 0.05, "#7A1218"), "#7A1218", soft=0.03, amount=0.85)
    m.peca("jaqueta", jaqueta, mat=M_TECIDO, res=100, tris=2800)


def _bend(c):
    def fn(p):
        p[:, 1] = p[:, 1] - c * p[:, 0] ** 2
        return p
    return fn


def _skin_pirata(m):
    from sdf3d import Warp, intersect as _inter
    b = partes()
    m.corpo(montar_corpo(b), tris=6800)
    x, y, z = head_pt(24, 9, -0.03)
    m.olho("d", (-x, y, z), 0.06, look=(-0.1, 0, 1), highlights=((0.32, 0.36, 0.2), (-0.28, -0.3, 0.09)))
    m.olho("e", (x, y, z), 0.056, look=(0.12, 0, 1), highlights=((-0.3, 0.34, 0.2), (0.28, -0.3, 0.09)))
    # camisa branca + listras azuis em peça separada (geometria nítida, sem borrar a cor)
    camisa = _casaco(b, t=0.024, y0=0.14, y1=0.435, cor="#F1EFE6", manga_y=0.22)
    m.peca("camisa", camisa, mat=M_TECIDO, res=104, tris=2600)
    bandas = union(*[rounded_cylinder((0, yc, 0), 0.7, 0.03, 0.004, "#2F5C9C") for yc in (0.185, 0.245, 0.305, 0.365, 0.425)], k=0.0)
    listras = intersect(camisa.offset(0.004), bandas).recolor(lambda p, c: np.broadcast_to(hexc("#2F5C9C"), c.shape).copy())
    m.peca("listras", listras, mat=M_TECIDO, res=104, tris=1600)
    faixa = torus((0, 0.158, -0.01), 0.275, 0.036, "#B5252E", soft=0.02, rot=(4, 0, 0)).union(
        capsule((0.19, 0.15, 0.2), (0.205, 0.07, 0.24), 0.024, "#B5252E"), k=0.02)
    m.peca("faixa", faixa, mat=M_TECIDO, res=96, tris=1000)
    # tapa-olho (+X) com tira
    ex, ey, ez = head_pt(24, 9, 0.0)
    tapa = union(ellipsoid((ex, ey, ez - 0.008), (0.082, 0.085, 0.04), "#1C1C22", soft=0.02, rot=(0, 24, 0)),
                 torus((0, 0.70, 0.04), 0.31, 0.011, "#1C1C22", rot=(-14, 0, 8)), k=0.01)
    m.peca("tapa_olho", tapa, mat=M_COURO, res=92, tris=1100)
    # chapéu bicórnio de capitão: aba larga curvada, copa, ribete dourado e caveira
    aba = ellipsoid((0, 0.885, 0.03), (0.42, 0.05, 0.225), "#1E1E26", soft=0.03)
    copa = ellipsoid((0, 0.96, 0.03), (0.225, 0.13, 0.215), "#1E1E26", soft=0.03)
    chapeu = Warp(union(aba, copa, k=0.05), _bend(1.0), pad=0.3)
    ribete = Warp(ellipsoid((0, 0.885, 0.03), (0.395, 3.0, 0.19), "#fff").shell(0.012), _bend(1.0), pad=0.3)
    chapeu = chapeu.tint(ribete, "#D5A93F", soft=0.006)
    cav = union(sphere((0, 0.975, 0.222), 0.032, "#fff"), rounded_box((0, 0.94, 0.222), (0.036, 0.024, 0.02), 0.008, "#fff"), k=0.01)
    chapeu = chapeu.tint(cav, "#EFEBDD", soft=0.004)
    m.peca("chapeu", chapeu, mat=M_TECIDO, res=124, tris=2800)
    br = torus(head_pt(-82, -2, 0.0), 0.034, 0.0072, "#E1B547", rot=(0, 0, 90))
    m.peca("brinco", br, mat=M_OURO, res=60, tris=300)


def _skin_ricaco(m):
    b = partes()
    m.corpo(montar_corpo(b), tris=6600)
    x, y, z = head_pt(24, 9, -0.03)
    m.olhos(x, y, z, 0.06)
    terno = _casaco(b, t=0.025, y0=0.10, y1=0.435, cor="#24242E", manga_y=0.235)
    terno = terno.sub(rounded_box((0, 0.30, 0.315), (0.17, 0.34, 0.1), 0.03, "#fff", rot=(-8, 0, 0)), k=0.02)
    m.peca("fraque", terno, mat=M_TECIDO, res=104, tris=2800)
    colete = rounded_box((0, 0.285, 0.262), (0.14, 0.27, 0.04), 0.018, "#F5F1E6", rot=(-8, 0, 0))
    m.peca("colete", colete, mat=M_TECIDO, res=72, tris=450)
    gravata = union(sphere((0, 0.395, 0.29), 0.021, "#B2202C"),
                    rounded_cone((-0.04, 0.395, 0.283), (-0.018, 0.395, 0.288), 0.03, 0.01, "#B2202C", soft=0.01),
                    rounded_cone((0.04, 0.395, 0.283), (0.018, 0.395, 0.288), 0.03, 0.01, "#B2202C", soft=0.01), k=0.012)
    m.peca("gravata_borboleta", gravata, mat=material(roughness=0.45), res=64, tris=450)
    botoes = union(*[sphere((0, 0.32 - 0.05 * i, 0.292 - 0.002 * i), 0.0105, "#DDB34C") for i in range(3)], k=0.0)
    m.peca("botoes", botoes, mat=M_OURO, res=64, tris=350)
    copa = rounded_cylinder((0, 1.02, 0.035), 0.19, 0.25, 0.04, "#1B1B22", soft=0.02)
    aba = rounded_cylinder((0, 0.895, 0.035), 0.29, 0.036, 0.016, "#1B1B22", soft=0.02)
    faixa = torus((0, 0.95, 0.035), 0.19, 0.027, "#8E1A24", soft=0.01)
    cart = union(copa, aba, k=0.012)
    cart = union(cart, faixa, k=0.006)
    m.peca("cartola", cart, mat=material(roughness=0.28), res=108, tris=2000)
    fivela = rounded_box((0, 0.95, 0.225), (0.07, 0.07, 0.016), 0.008, "#E2B84A").sub(rounded_box((0, 0.95, 0.23), (0.04, 0.04, 0.02), 0.006, "#fff"), k=0.004)
    m.peca("cartola_fivela", fivela, mat=M_OURO, res=64, tris=250)
    ex, ey, ez = head_pt(-24, 9, 0.0)
    aro = torus((ex, ey, ez + 0.025), 0.07, 0.0095, "#E0B545", rot=(90, 0, 0))
    corr = curve_tube((ex - 0.02, ey - 0.07, ez + 0.02), (ex + 0.0, ey - 0.15, ez + 0.1), (0.02, 0.30, 0.285), 0.0055, 0.0055, "#E0B545")
    m.peca("monoculo", union(aro, corr, k=0.004), mat=M_OURO, res=84, tris=700)
    m.peca("monoculo_vidro", rounded_cylinder((ex, ey, ez + 0.025), 0.068, 0.006, 0.003, "#DFF0F7", rot=(90, 0, 0)), mat=M_VIDRO, res=60, tris=250)
    # saco de dinheiro com cifrão em relevo dourado + moedas
    sx0, sy0, sz0 = 0.43, 0.0, 0.17
    saco = ellipsoid((sx0, sy0 + 0.115, sz0), (0.14, 0.12, 0.13), "#C9AC76", soft=0.05)
    pescoco = rounded_cone((sx0, sy0 + 0.2, sz0), (sx0, sy0 + 0.29, sz0), 0.06, 0.04, "#C9AC76", soft=0.03)
    ponta = ellipsoid((sx0, sy0 + 0.325, sz0), (0.085, 0.05, 0.075), "#C9AC76", soft=0.03)
    saco = union(saco, pescoco, ponta, k=0.045)
    fio = torus((sx0, sy0 + 0.245, sz0), 0.05, 0.013, "#7A5A33")
    m.peca("saco", union(saco, fio, k=0.012), mat=M_TECIDO, res=88, tris=1300)
    zf = sz0 + 0.128
    pts = [(sx0 + 0.035, sy0 + 0.20, zf), (sx0 + 0.005, sy0 + 0.215, zf + 0.008), (sx0 - 0.03, sy0 + 0.18, zf + 0.006),
           (sx0, sy0 + 0.135, zf + 0.012), (sx0 + 0.035, sy0 + 0.09, zf + 0.008), (sx0 - 0.005, sy0 + 0.06, zf - 0.004)]
    cifrao = union(tube(pts, 0.0095, "#E0B545"), capsule((sx0, sy0 + 0.235, zf + 0.004), (sx0, sy0 + 0.035, zf - 0.006), 0.007, "#E0B545"), k=0.004)
    m.peca("saco_cifrao", cifrao, mat=M_OURO, res=64, tris=400)
    moedas = union(rounded_cylinder((0.285, 0.0105, 0.33), 0.065, 0.021, 0.008, "#E3B845"),
                   rounded_cylinder((0.292, 0.0315, 0.335), 0.065, 0.021, 0.008, "#E3B845", rot=(0, 25, 0)),
                   rounded_cylinder((0.28, 0.0525, 0.33), 0.065, 0.021, 0.008, "#E3B845", rot=(0, 50, 0)),
                   rounded_cylinder((0.40, 0.065, 0.30), 0.065, 0.021, 0.008, "#E3B845", rot=(78, 20, 0)), k=0.0)
    m.peca("moedas", moedas, mat=M_OURO, res=72, tris=800)


SKINS = [
    {"id": "classico", "nome": "Pato", "descricao": "Quá! Cada centavo guardado vale uma boa nadada.",
     "personalidade": "fofo", "build": _skin_classico},
    {"id": "detetive", "nome": "PatoDetetive", "descricao": "Investiga cada centavo sumido da sua carteira.",
     "personalidade": "detetive", "build": _skin_detetive},
    {"id": "psicopato", "nome": "Psicopato", "descricao": "Sorri torto quando você gasta sem planejar. Quá-quá-quá.",
     "personalidade": "sombrio", "build": _skin_psicopato},
    {"id": "jason", "nome": "PatoJason", "descricao": "Aparece de surpresa quando a fatura estoura.",
     "personalidade": "sombrio", "build": _skin_jason},
    {"id": "pirata", "nome": "Pato Pirata", "descricao": "Caça tesouros escondidos no seu orçamento.",
     "personalidade": "pirata", "build": _skin_pirata},
    {"id": "ricaco", "nome": "Pato Ricaço", "descricao": "Cartola na cabeça e saldo no azul, como manda a etiqueta.",
     "personalidade": "nobre", "build": _skin_ricaco},
]
