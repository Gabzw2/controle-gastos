#!/usr/bin/env python3
"""Família de dragões de RPG de ação (7 skins): corpo heroico bípede de proporção chibi, para `dragao.py`.

Não roda sozinho: `dragao.gerar()` chama `gerar()` daqui para todas as skins em `EPICOS`, passando o próprio módulo
(`iniciar(D)`) para compartilhar paleta (ROW), helpers (tubo, folha, casco...) e o exportador (`normalizar_e_montar`).
Mesma base de corpo nas sete ("irmãos"); mudam paleta, chifres, olhos, asas, armadura, cauda e ornamentos:
  classico  verde equilibrado, armadura de bronze, chifres de osso curvos, cauda em lança de ouro
  fogo      laranja-magma, chifres negros curvos com ponta em brasa, placas de carvão com veios de brasa, chamas
  gelo      azul-gelo, cristais nas costas/ombros/cauda, asas facetadas azuladas, armadura prateada
  tesouro   âmbar e ouro, placas douradas com gemas (rubi/safira), diadema, bolsa de moedas presa ao cinto
  sombrio   roxo com espinhos (colar, ombros, cotovelos), chifres longos serrilhados, asas rasgadas
  negro     preto-azulado, detalhes ciano luminosos, coroa de chifres em leque, o mais imponente
  vermelho  vermelho e dourado, armadura de ouro, chifres escuros, chamas na cauda
Peças: crânio + focinho comprido e anguloso + mandíbula, chifres, nadadeiras de bochecha, peito estufado com gema
engastada e peitorais, placas da barriga, gorjal, ombreiras, braceletes, cinto, grevas, braços/pernas com garras,
asas grandes recortadas (membrana + osso + dedos + veios), cauda longa com ponta afiada, espinhos dorsais.
"""
import math
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

D = None   # módulo dragao (injetado)
ESC_CAB = 1.0
EPICOS = ("classico", "fogo", "gelo", "tesouro", "sombrio", "negro", "vermelho")

COMUM_EXTRA = ["metal", "metal2", "gema", "gema2", "veio", "veio2", "chama", "chama2", "lamina", "lamina2",
               "fogo_a", "fogo_b", "cristal", "cristal2"]

PALETAS = {
    "classico": dict(
        pele="4DBE55", barriga="F8EAB6", barriga2="EDD68C", focinho="62CC5C", chifre="F4E6BC", asa="A5E26E",
        osso="2C7F3C", espinho="F3D878", rubor="000000", iris="FFC933", metal="D9A441", metal2="8C5A22",
        gema="E0364B", gema2="FFF08A", veio="3E9B4A", veio2="FFFFFF", chama="FFCF3A", chama2="FFF08A",
        lamina="F3D878", lamina2="B8821A", fogo_a="FFCF3A", fogo_b="FFF08A", cristal="A5E26E", cristal2="F8EAB6"),
    "fogo": dict(
        pele="E8571E", barriga="FFD27A", barriga2="FFB347", focinho="EE6A28", chifre="2A2024", asa="8E1F2F",
        osso="FF7A2B", espinho="3A2A2E", rubor="000000", iris="FFE45A", metal="463337", metal2="FF8A1F",
        gema="FFB02E", gema2="FFF08A", veio="FF9A1F", veio2="FFE680", chama="FF6A1A", chama2="FFE066",
        lamina="3A2A2E", lamina2="FF9A1F", fogo_a="FF8A1F", fogo_b="FFE97A", cristal="FF8A1F", cristal2="FFE066"),
    "gelo": dict(
        pele="6EC0F2", barriga="F2FAFF", barriga2="D0E9FA", focinho="8BCDF5", chifre="E9FAFF", asa="B9E6FF",
        osso="3F8AD0", espinho="A8E4FF", rubor="000000", iris="2E3FD8", metal="DCEBF7", metal2="5C9BD6",
        gema="7CE7FF", gema2="FFFFFF", veio="FFFFFF", veio2="E8FBFF", chama="8FE0FF", chama2="FFFFFF",
        lamina="9EDCFF", lamina2="FFFFFF", fogo_a="8FE0FF", fogo_b="FFFFFF", cristal="8FDBFF", cristal2="E8FBFF"),
    "tesouro": dict(
        pele="EE9B22", barriga="FFE8A4", barriga2="FFD070", focinho="F3AA38", chifre="FFF4CE", asa="E2641E",
        osso="8A3A14", espinho="FFD93B", rubor="000000", iris="14A85A", metal="FFD93B", metal2="B97A12",
        gema="E0364B", gema2="3C83E3", veio="FFE680", veio2="FFFFFF", chama="FFD93B", chama2="FFF3A0",
        lamina="FFD93B", lamina2="B97A12", fogo_a="FFD93B", fogo_b="FFF3A0", cristal="FFD93B", cristal2="FFF3A0"),
    "sombrio": dict(
        pele="5B3E92", barriga="B79BE3", barriga2="9A7FD0", focinho="6B4FA8", chifre="EFE6FB", asa="3A2470",
        osso="8E72CF", espinho="E4D8F6", rubor="000000", iris="E6FF3A", metal="2D1F4D", metal2="B79BE3",
        gema="FF3FD0", gema2="FF9AF0", veio="D04CFF", veio2="F6C8FF", chama="9B5BFF", chama2="EBCBFF",
        lamina="C9B8EE", lamina2="FF3FD0", fogo_a="9B5BFF", fogo_b="EBCBFF", cristal="D04CFF", cristal2="F6C8FF"),
    "negro": dict(
        pele="1E2B43", barriga="6F83A6", barriga2="566A8E", focinho="2B4163", chifre="D8E4F0", asa="33307F",
        osso="4C6A96", espinho="BFD3E8", rubor="000000", iris="36E6FF", metal="AEBBD0", metal2="55668A",
        gema="19D4F2", gema2="7AF0FF", veio="27D9FF", veio2="D2FBFF", chama="1FB4E8", chama2="BFF4FF",
        lamina="1D9FD0", lamina2="8DEBFF", fogo_a="1FB4E8", fogo_b="BFF4FF", cristal="29C7F0", cristal2="BFF4FF"),
    "vermelho": dict(
        pele="D1262F", barriga="FBE6B0", barriga2="F2C25E", focinho="DE3B36", chifre="3D2B36", asa="FF8A2A",
        osso="8F1822", espinho="F6C445", rubor="000000", iris="FFE24A", metal="F5C23E", metal2="C58A1D",
        gema="FF7412", gema2="FFE066", veio="FFB020", veio2="FFF08A", chama="FF4A1C", chama2="FFE066",
        lamina="E8590C", lamina2="FFC83A", fogo_a="FFB22E", fogo_b="FFF3A0", cristal="FFB020", cristal2="FFF08A"),
}
# brilho próprio (faixa clara da rampa) onde "base clareado" não serve; o resto recebe um clareado suave (iniciar)
BRILHO_CUSTOM = {
    "negro": {"pele": "4A6A96", "barriga": "A9BBD6", "barriga2": "8EA3C4", "focinho": "5B83B0", "asa": "5A55C0",
              "osso": "7FA2CC", "chifre": "F2F7FF", "espinho": "EAF3FF", "metal": "E8F0FF", "metal2": "8FA0C4",
              "gema": "8FF4FF", "lamina": "5BD3F5", "lamina2": "E0FCFF"},
    "vermelho": {"pele": "F2593F", "barriga": "FFF6D8", "barriga2": "FFE08F", "focinho": "F5704B", "asa": "FFB74F",
                 "osso": "CC3B3B", "chifre": "74595F", "espinho": "FFE27E", "metal": "FFE486", "metal2": "E2AE3A",
                 "gema": "FFB04D", "lamina": "FF9A3A", "lamina2": "FFF0A0"},
    "fogo": {"chifre": "5C4A50", "espinho": "6A545A", "metal": "6B5559", "lamina": "6B5559", "asa": "B83A48"},
    "sombrio": {"metal": "55407F", "asa": "5A3E9A"},
}
AUTO_BRILHO = ("pele", "barriga", "barriga2", "focinho", "asa", "osso")
TINTAS = {"negro": ((0.62, 0.70, 0.88), (0.36, 0.42, 0.66)), "vermelho": ((0.80, 0.60, 0.72), (0.56, 0.36, 0.56)),
          "fogo": ((0.80, 0.62, 0.78), (0.58, 0.40, 0.62)), "tesouro": ((0.86, 0.66, 0.74), (0.66, 0.44, 0.58))}

# ---------------------------------------------------------------- asas (uma tabela por silhueta)
def asa(raiz=(0.09, 0.52, -0.12), cot=(0.25, 0.70, -0.17), pulso=(0.39, 0.90, -0.22), pontas=None, inner=(0.14, 0.335, -0.215),
        sag=0.24):
    return dict(raiz=raiz, cot=cot, pulso=pulso, inner=inner, sag=sag,
                pontas=pontas or [(0.47, 1.085, -0.30), (0.72, 0.99, -0.34), (0.80, 0.78, -0.35), (0.68, 0.55, -0.31)])


ASAS = {
    "negro": asa(),
    "vermelho": asa(),
    "classico": asa(cot=(0.23, 0.66, -0.16), pulso=(0.35, 0.84, -0.20), sag=0.21,
                    pontas=[(0.43, 1.0, -0.27), (0.64, 0.92, -0.31), (0.66, 0.70, -0.32), (0.52, 0.50, -0.28)]),
    "fogo": asa(pulso=(0.40, 0.92, -0.22), sag=0.30,
                pontas=[(0.50, 1.12, -0.30), (0.78, 1.03, -0.34), (0.88, 0.80, -0.36), (0.74, 0.56, -0.33)]),
    "gelo": asa(pulso=(0.39, 0.90, -0.22), sag=0.06,
                pontas=[(0.46, 1.10, -0.30), (0.70, 1.02, -0.34), (0.83, 0.84, -0.35), (0.70, 0.58, -0.31)]),
    "tesouro": asa(cot=(0.23, 0.66, -0.16), pulso=(0.35, 0.85, -0.20), sag=0.20,
                   pontas=[(0.44, 1.0, -0.27), (0.65, 0.92, -0.31), (0.68, 0.70, -0.32), (0.54, 0.50, -0.28)]),
    "sombrio": asa(pulso=(0.40, 0.93, -0.22), sag=0.31,
                   pontas=[(0.45, 1.13, -0.30), (0.67, 1.07, -0.33), (0.83, 0.92, -0.35), (0.86, 0.70, -0.36),
                           (0.68, 0.50, -0.32)]),
}

# ---------------------------------------------------------------- chifres: (pontos, raios, linhas por trecho ou None)
H_NEGRO = [
    ([(0.10, 0.885, -0.01), (0.135, 0.955, -0.05), (0.165, 1.03, -0.12), (0.165, 1.095, -0.22), (0.135, 1.13, -0.32)],
     [0.060, 0.054, 0.040, 0.024, 0.004], None),
    ([(0.155, 0.855, -0.02), (0.22, 0.89, -0.06), (0.28, 0.94, -0.13), (0.32, 1.0, -0.22)],
     [0.046, 0.040, 0.026, 0.004], None),
    ([(0.08, 0.925, 0.07), (0.092, 0.975, 0.065), (0.09, 1.025, 0.04)], [0.030, 0.022, 0.004], None),
]
HORNS = {
    "negro": H_NEGRO,
    "vermelho": H_NEGRO,
    "classico": [
        ([(0.11, 0.885, 0.0), (0.145, 0.945, -0.03), (0.158, 1.0, -0.08), (0.145, 1.05, -0.16)],
         [0.058, 0.048, 0.030, 0.004], None),
        ([(0.17, 0.85, -0.02), (0.225, 0.875, -0.06), (0.265, 0.92, -0.11)], [0.040, 0.030, 0.004], None),
    ],
    "fogo": [   # grandes e curvos (carneiro), ponta em brasa
        ([(0.11, 0.885, -0.01), (0.20, 0.925, -0.05), (0.285, 0.985, -0.07), (0.33, 1.075, -0.03), (0.315, 1.15, 0.06)],
         [0.064, 0.057, 0.046, 0.030, 0.004], ["chifre", "chifre", "chifre", "fogo_a"]),
        ([(0.08, 0.915, -0.03), (0.10, 0.985, -0.09), (0.088, 1.04, -0.18)], [0.040, 0.030, 0.004], None),
    ],
    "gelo": [   # cristais facetados
        ([(0.12, 0.88, 0.0), (0.15, 0.955, -0.02), (0.17, 1.04, -0.06), (0.18, 1.12, -0.10)],
         [0.058, 0.052, 0.036, 0.004], None),
        ([(0.18, 0.86, -0.02), (0.26, 0.895, -0.05), (0.32, 0.95, -0.09)], [0.042, 0.034, 0.004], None),
    ],
    "tesouro": [   # lira dourada
        ([(0.12, 0.88, 0.02), (0.20, 0.925, 0.035), (0.255, 0.995, 0.015), (0.262, 1.075, -0.03), (0.235, 1.13, -0.08)],
         [0.058, 0.052, 0.038, 0.022, 0.004], None),
        ([(0.08, 0.92, -0.02), (0.095, 0.99, -0.07), (0.085, 1.04, -0.14)], [0.038, 0.028, 0.004], None),
    ],
    "sombrio": [   # longos, varridos para trás, serrilhados
        ([(0.10, 0.885, -0.01), (0.13, 0.96, -0.06), (0.15, 1.03, -0.14), (0.14, 1.09, -0.25), (0.10, 1.125, -0.37)],
         [0.064, 0.056, 0.044, 0.027, 0.004], None),
        ([(0.17, 0.855, -0.02), (0.25, 0.875, -0.08), (0.325, 0.915, -0.15), (0.375, 0.98, -0.22)],
         [0.048, 0.040, 0.026, 0.004], None),
        ([(0.07, 0.925, 0.06), (0.082, 0.985, 0.055), (0.078, 1.04, 0.03)], [0.030, 0.022, 0.004], None),
    ],
}

CONFIG = {
    "classico": dict(
        olho_ang=8, olho_corte=0.80, pupila=0.46, ombreira="placa", om_k=0.8, armadura=("gorjal", "bracelete", "cinto"),
        peitoral=False, veio_asa="veio", veios_corpo=False, cauda="lanca", cauda_tam=(0.30, 0.105), chama_cauda=False,
        dorsal=("espinho", 0.055, 0.024, 1.0), gema_cor="gema", crista=False, presas=True, queixo=0.0, brow=0.9),
    "fogo": dict(
        olho_ang=20, olho_corte=0.54, pupila=0.24, ombreira="brasa", om_k=1.0,
        armadura=("gorjal", "bracelete", "cinto", "greva"), peitoral=True, veio_asa="veio", veios_corpo=True,
        cauda="seta", cauda_tam=(0.36, 0.13), chama_cauda=True, dorsal=("espinho", 0.075, 0.028, 1.1), gema_cor="gema",
        crista=True, presas=True, queixo=0.06, brow=1.15, tufo=True, punho_fogo=True),
    "gelo": dict(
        olho_ang=7, olho_corte=0.55, pupila=0.40, ombreira="cristal", om_k=1.0,
        armadura=("gorjal", "bracelete", "cinto", "greva"), peitoral=True, veio_asa="veio", veios_corpo=False,
        cauda="cristais", cauda_tam=(0.30, 0.10), chama_cauda=False, dorsal=("cristal", 0.10, 0.034, 1.25),
        gema_cor="gema", crista=False, presas=False, queixo=0.0, brow=1.0, cristais_costas=True),
    "tesouro": dict(
        olho_ang=10, olho_corte=0.70, pupila=0.40, ombreira="gema", om_k=1.0,
        armadura=("gorjal", "bracelete", "cinto", "greva"), peitoral=True, veio_asa="veio", veios_corpo=False,
        cauda="seta", cauda_tam=(0.32, 0.12), chama_cauda=False, dorsal=("espinho", 0.065, 0.026, 1.0),
        gema_cor="gema", crista=False, presas=False, queixo=0.0, brow=1.0, diadema=True, moedas=True),
    "sombrio": dict(
        olho_ang=18, olho_corte=0.58, pupila=0.20, ombreira="espinhos", om_k=1.0,
        armadura=("gorjal", "bracelete", "cinto", "greva"), peitoral=True, veio_asa="veio", veios_corpo=True,
        cauda="barbela", cauda_tam=(0.36, 0.14), chama_cauda=False, dorsal=("espinho", 0.09, 0.030, 1.15),
        gema_cor="gema", crista=True, presas=True, queixo=0.075, brow=1.2, colar_espinhos=True, cotovelos=True),
    "negro": dict(
        olho_ang=14, olho_corte=0.62, pupila=0.26, ombreira="placa", om_k=1.0,
        armadura=("gorjal", "bracelete", "cinto", "greva"), peitoral=True, veio_asa="veio", veios_corpo=True,
        cauda="lamina", cauda_tam=(0.38, 0.135), chama_cauda=False, dorsal=("espinho", 0.062, 0.026, 1.0),
        gema_cor="gema", crista=True, presas=True, queixo=0.0, brow=1.0),
    "vermelho": dict(
        olho_ang=17, olho_corte=0.58, pupila=0.26, ombreira="placa", om_k=1.0,
        armadura=("gorjal", "bracelete", "cinto", "greva"), peitoral=True, veio_asa="veio2", veios_corpo=True,
        cauda="lamina", cauda_tam=(0.38, 0.135), chama_cauda=True, dorsal=("espinho", 0.062, 0.026, 1.0),
        gema_cor="gema", crista=True, presas=True, queixo=0.0, brow=1.0),
}

# nomes dos helpers de dragao.py usados aqui (ligados em iniciar)
_USADOS = ("tubo folha poligonos solidify bevel aplicar subdiv bvh_de projetar projetar_atras uv_toon uv_const objeto V "
           "G lerp espinho cristal chama disco decal risco R unit mod juntar ntris partir_objeto elipsoide_eixos escalar_cabeca cabeca_ponto").split()


def _clarear(hexa, f):
    c = [int(hexa[i:i + 2], 16) for i in (0, 2, 4)]
    return "".join(f"{round(v + (255 - v) * f):02X}" for v in c)


def iniciar(dragao):
    global D
    D = dragao
    g = globals()
    for n in _USADOS:
        g[n] = getattr(D, n)
    for sk, pal in PALETAS.items():
        D.SKINS[sk] = dict(pal)
    D.BRILHO.update({"metal", "metal2", "gema", "gema2", "chama", "chama2", "lamina", "lamina2", "cristal", "cristal2"})
    D.PLANAS.update({"veio", "veio2", "fogo_a", "fogo_b"})
    for sk in PALETAS:
        c = dict(BRILHO_CUSTOM.get(sk, {}))
        if sk not in BRILHO_CUSTOM or len(c) < 4:
            for n in AUTO_BRILHO:
                c.setdefault(n, _clarear(PALETAS[sk][n], 0.26))
        D.BRILHO_CUSTOM[sk] = c
    D.TINTAS.update(TINTAS)


def elip_rot(bm, centro, n, raios, row, ang=0.0, corte_topo=None, off=(0, 0, 0)):
    """Como elipsoide_sup, com o plano local girado `ang` graus em volta da normal (olhos inclinados)."""
    n = unit(n)
    xa = Vector((0, 1, 0)).cross(n)
    if xa.length < 1e-4:
        xa = Vector((1, 0, 0))
    xa.normalize()
    ya = n.cross(xa).normalized()
    a = math.radians(ang)
    xr = xa * math.cos(a) + ya * math.sin(a)
    yr = -xa * math.sin(a) + ya * math.cos(a)
    M = Matrix(((xr.x, yr.x, n.x), (xr.y, yr.y, n.y), (xr.z, yr.z, n.z)))
    tmp = bmesh.new()
    bmesh.ops.create_uvsphere(tmp, u_segments=10, v_segments=6, radius=1.0)
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    mp = {}
    for v in tmp.verts:
        lx, ly, lz = v.co.x * raios[0], v.co.y * raios[1], v.co.z * raios[2]
        if corte_topo is not None:
            ly = min(ly, corte_topo * raios[1])
        q = M @ Vector((lx + off[0], ly + off[1], lz + off[2])) + Vector(centro)
        mp[v] = bm.verts.new(V(q))
    for f in tmp.faces:
        nf = bm.faces.new([mp[v] for v in f.verts])
        nf.material_index = row
    tmp.free()


def criar_olhos(skin, olhos_def):
    cfg = CONFIG[skin]
    res = []
    for lado, p, n in olhos_def:
        bm = bmesh.new()
        k = ESC_CAB * 1.05
        rx_, ry_, d = 0.052 * k, 0.056 * k, 0.020 * k
        ang = cfg["olho_ang"] * lado
        centro = p - n * 0.002
        # íris colorida com tampa (pálpebra) reta e inclinada: olhar intenso; pupila (fenda ou redonda) + brilhos
        elip_rot(bm, centro, n, (rx_, ry_, d), R("iris"), ang, corte_topo=cfg["olho_corte"])
        elip_rot(bm, centro, n, (rx_ * cfg["pupila"], ry_ * 0.82, d), R("preto"), ang, corte_topo=cfg["olho_corte"],
                 off=(0, -ry_ * 0.04, d * 0.22))
        elip_rot(bm, centro, n, (rx_ * 0.26, ry_ * 0.22, d * 0.38), R("branco"), ang,
                 off=(-rx_ * 0.30, -ry_ * 0.05, d * 0.9))
        ob = objeto("olho_e" if lado == 1 else "olho_d", bm)
        uv_const(ob)
        res.append((ob, centro))
    return res


def caminho_pt(P, t):
    """Ponto numa polilinha por parâmetro t em [0, len-1]."""
    i = min(int(t), len(P) - 2)
    return Vector(P[i]).lerp(Vector(P[i + 1]), t - i)


def ponta_cauda(tip, tdir, L, Wd, forma, row):
    """Polígono da lâmina (plano que contém a direção da cauda e Y). forma: lista (t, largura relativa) do lado direito."""
    side = Vector((tdir.y, -tdir.x, 0)).normalized()
    b = tip - tdir * 0.012
    pts = [tuple(b)] + [tuple(b + tdir * (t * L) + side * (w * Wd)) for t, w in forma] + [tuple(b + tdir * L)] \
        + [tuple(b + tdir * (t * L) - side * (w * Wd)) for t, w in reversed(forma)]
    return poligonos("lamina", [pts], [row]), b, side


FORMAS = {
    "lamina": [(0.34, 1.0)],                                  # losango
    "lanca": [(0.22, 0.55), (0.50, 1.0), (0.74, 0.46)],       # folha de lança
    "seta": [(0.16, 0.40), (0.46, 1.0), (0.52, 0.42)],        # ponta de flecha com farpas
    "barbela": [(0.14, 0.30), (0.30, 1.0), (0.40, 0.34), (0.55, 0.78), (0.64, 0.30)],   # lança farpada
}


def construir(skin, verbose=False):
    cfg = CONFIG[skin]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    partes = {"corpo": [], "acc_cabeca": [], "acc_mao": [], "acc_corpo": [], "mandibula": []}
    olhos_def = []
    D.HEAD_OBS.clear()

    def add(grupo, ob, t, const=False, head=False):
        if not const:
            uv_toon(ob)
        partes[grupo].append((ob, t))
        if head:
            D.HEAD_OBS.append(ob)
        return ob

    def suave(ob, n=1):
        subdiv(ob, n)
        aplicar(ob)
        return ob

    metal, metal2 = R("metal"), R("metal2")
    armadura = cfg["armadura"]

    # ================================================= cabeça
    ys = [0.595, 0.63, 0.68, 0.74, 0.80, 0.855, 0.90, 0.925]
    rx = [0.09, 0.145, 0.19, 0.21, 0.216, 0.203, 0.162, 0.075]
    rz = [0.08, 0.13, 0.168, 0.184, 0.186, 0.173, 0.14, 0.065]
    zo = [0.0, 0.0, 0.01, 0.02, 0.025, 0.025, 0.02, 0.0]
    cab = tubo("cranio", [(0, y, z) for y, z in zip(ys, zo)], rx, rz, segs=12, linhas=[R("pele")] * 7)
    suave(cab)
    add("corpo", cab, 0.012, head=True)

    # focinho de dragão de RPG: cunha curta e angulosa (seção hexagonal de topo reto, sem subdivisão) + mandíbula
    # (z, topo, meio, base, meia-largura topo, meio, base)
    secs = [(0.09, 0.810, 0.760, 0.650, 0.092, 0.128, 0.086), (0.17, 0.800, 0.748, 0.648, 0.084, 0.122, 0.080),
            (0.24, 0.782, 0.735, 0.646, 0.072, 0.108, 0.068), (0.295, 0.762, 0.722, 0.646, 0.058, 0.086, 0.056),
            (0.335, 0.742, 0.708, 0.652, 0.042, 0.060, 0.042)]
    bmf = bmesh.new()
    aneis_f = []
    for z, yt, ym, yb, wt, wm, wb in secs:
        aneis_f.append([bmf.verts.new(V((x, y, z))) for x, y in
                        ((-wt, yt), (wt, yt), (wm, ym), (wb, yb), (-wb, yb), (-wm, ym))])
    for i in range(len(secs) - 1):
        for k in range(6):
            f = bmf.faces.new((aneis_f[i][k], aneis_f[i + 1][k], aneis_f[i + 1][(k + 1) % 6], aneis_f[i][(k + 1) % 6]))
            f.material_index = R("focinho")
    for an, rev in ((aneis_f[0], True), (aneis_f[-1], False)):
        f = bmf.faces.new(an[::-1] if rev else an)
        f.material_index = R("focinho")
    bmesh.ops.recalc_face_normals(bmf, faces=bmf.faces)
    foc = objeto("focinho", bmf)
    bevel(foc, 0.006)
    aplicar(foc)
    bvh_cabeca = bvh_de(cab)
    bvh_cara = bvh_de(cab, foc)
    # boca: o focinho é cortado por um plano levemente inclinado; a parte de baixo é a mandibula (objeto próprio,
    # dobradiça no canto de trás da boca); as tampas do corte são o interior escuro
    z0, zp = 0.09, 0.335
    yc0, yc1 = 0.700, 0.676
    inc = (yc1 - yc0) / (zp - z0)
    sup, inf = D.partir_objeto(foc, (0, yc0, z0), (0, 1, -inc), 0.005, R("boca"), R("boca"))
    bpy.data.objects.remove(foc)
    add("corpo", sup, 0.010, head=True)
    add("mandibula", inf, 0.009, head=True)
    D.DOBRADICA["p"] = Vector((0.0, yc0 + inc * 0.04, 0.13))
    cav = bmesh.new()
    D.elipsoide_eixos(cav, (0.0, yc0 + inc * 0.12, 0.19), (0.070, 0.030, 0.06), R("boca"))
    add("corpo", objeto("cavidade", cav), 0.0, True, True)
    lg = bmesh.new()
    D.elipsoide_eixos(lg, (0.0, yc0 + inc * 0.22 - 0.002, 0.23), (0.042, 0.014, 0.075), R("lingua"))
    add("mandibula", objeto("lingua", lg), 0.0, head=True)

    # arcada superciliar: osso grosso que desce para o centro (olhar bravo/confiante) e se projeta sobre os olhos
    bk = cfg["brow"]
    for lado in (1, -1):
        pts = []
        for x, y in ((0.030, 0.878), (0.085, 0.892), (0.140, 0.912), (0.200, 0.925)):
            p, n = projetar(bvh_cabeca, x * lado, y, 0.012)
            pts.append(tuple(p))
        sb = tubo("sobr", pts, [0.026 * bk, 0.032 * bk, 0.030 * bk, 0.014], [0.024 * bk, 0.028 * bk, 0.024 * bk, 0.012],
                  segs=6, linhas=[R("osso")] * 3)
        suave(sb)
        add("corpo", sb, 0.007, head=True)
        # ponta óssea no fim da arcada
        pe_, ne_ = projetar(bvh_cabeca, 0.20 * lado, 0.925, 0.0)
        add("corpo", espinho("sobr_ponta", tuple(pe_), (0.8 * lado, 0.35, -0.7), 0.055, 0.020, R("chifre"), segs=6),
            0.006, head=True)

    # ================================================= tronco: peito estufado
    # (começa entre as pernas e termina dentro da cabeça: o maior volume de caixa entre as ilhas centrais é o tronco)
    ty = [0.13, 0.20, 0.26, 0.33, 0.40, 0.47, 0.53, 0.575, 0.605, 0.66]
    tz = [-0.02, -0.02, -0.01, 0.01, 0.04, 0.08, 0.085, 0.05, 0.03, 0.03]
    trx = [0.085, 0.12, 0.135, 0.15, 0.178, 0.212, 0.200, 0.15, 0.11, 0.09]
    trz = [0.075, 0.10, 0.115, 0.125, 0.145, 0.168, 0.145, 0.115, 0.09, 0.075]
    tro = tubo("tronco", [(0, y, z) for y, z in zip(ty, tz)], trx, trz, segs=14, linhas=[R("pele")] * 9)
    suave(tro)
    add("corpo", tro, 0.012)
    bvh_tronco = bvh_de(tro)
    bvh_costas = bvh_de(tro, cab)

    # placas da barriga (alternadas), afuniladas para o peito
    nplacas = 5
    y0, y1 = 0.205, 0.45
    for i in range(nplacas):
        ya = lerp(y0, y1, i / nplacas)
        yb = lerp(y0, y1, (i + 1) / nplacas) + 0.004

        def placa(s, t, ya=ya, yb=yb):
            y = lerp(ya, yb, t)
            u = (y - y0) / (y1 - y0)
            w = 0.112 * (1.0 - 0.18 * u) * (0.78 + 0.22 * math.sin(math.pi * min(1.0, 0.25 + 0.75 * u))) + 0.012
            x = lerp(-1, 1, s) * w
            p, n = projetar(bvh_tronco, x, y, 0.004)
            return tuple(p)
        pl = folha("placa", placa, 6, 2, R("barriga") if i % 2 == 0 else R("barriga2"))
        solidify(pl, 0.005)
        aplicar(pl)
        add("corpo", pl, 0.0)

    # peitorais: duas placas angulares de metal ladeando a gema (peito definido)
    if cfg["peitoral"]:
        for lado in (1, -1):
            def peit(s, t, lado=lado):
                x = lerp(0.062, 0.158, s) * lado
                ylo = 0.468 + 0.058 * s
                yhi = 0.592 - 0.030 * s
                y = lerp(ylo, yhi, t)
                p, n = projetar(bvh_tronco, x, y, 0.007)
                return tuple(p)
            pe_ = folha("peitoral", peit, 3, 3, metal2)
            solidify(pe_, 0.008)
            bevel(pe_, 0.003)
            aplicar(pe_)
            add("acc_corpo", pe_, 0.006)

    # gema do peito engastada (moldura de metal + gema + brilho)
    gem_y = 0.497
    add("corpo", decal("moldura", bvh_tronco, 0.0, gem_y, (0.060, 0.068, 0.020), metal, aprof=0.006), 0.0, True)
    add("corpo", decal("gema", bvh_tronco, 0.0, gem_y, (0.041, 0.049, 0.027), R(cfg["gema_cor"]), aprof=0.004), 0.0, True)
    add("corpo", decal("brilho", bvh_tronco, -0.012, gem_y + 0.016, (0.012, 0.016, 0.030), R("veio2"), aprof=0.004),
        0.0, True)

    # gorjal (colar de metal) e cinto
    if "gorjal" in armadura:
        gor = tubo("gorjal", [(0, 0.585, 0.02), (0, 0.598, 0.02), (0, 0.612, 0.02)], [0.150, 0.158, 0.146],
                   [0.128, 0.134, 0.122], segs=14, linhas=[metal, metal], tampa0=False, tampa1=False)
        suave(gor)
        add("acc_corpo", gor, 0.008)
    if "cinto" in armadura:
        cin = tubo("cinto", [(0, 0.262, -0.012), (0, 0.277, -0.012), (0, 0.292, -0.012)], [0.147, 0.152, 0.144],
                   [0.127, 0.132, 0.124], segs=14, linhas=[metal2, metal2], tampa0=False, tampa1=False)
        suave(cin)
        add("acc_corpo", cin, 0.008)
        fiv = decal("fivela", bvh_tronco, 0.0, 0.277, (0.034, 0.030, 0.014), metal, aprof=0.002)
        add("acc_corpo", fiv, 0.0, True)

    if cfg.get("moedas"):
        # bolsa de moedas presa ao cinto (acompanha o corpo)
        for lado in (1,):
            bo = tubo("bolsa", [(0.150, 0.215, 0.07), (0.158, 0.245, 0.075), (0.150, 0.275, 0.07), (0.145, 0.295, 0.068)],
                      [0.046, 0.058, 0.040, 0.012], [0.044, 0.054, 0.038, 0.012], segs=10, linhas=[metal2] * 3)
            suave(bo)
            add("acc_corpo", bo, 0.008)
            for k, (dz, dy) in enumerate(((0.0, 0.0), (0.05, -0.02), (-0.05, -0.015))):
                add("acc_corpo", D.disco("moeda", (-0.15, 0.255 + dy, 0.08 + dz), (-1.0, 0.1, 0.0), 0.034, 0.008,
                                         [metal, metal2, metal], segs=12), 0.005)

    # ================================================= pernas e pés
    for lado in (1, -1):
        x = 0.098 * lado
        per = tubo("perna", [(x, 0.25, 0.0), (x * 1.10, 0.17, 0.035), (x * 1.14, 0.095, 0.035), (x * 1.14, 0.05, 0.04)],
                   [0.092, 0.082, 0.066, 0.060], [0.088, 0.080, 0.064, 0.058], segs=10, linhas=[R("pele")] * 3)
        suave(per)
        add("corpo", per, 0.010)
        xp = x * 1.14
        pe = tubo("pe", [(xp, 0.036, z) for z in (-0.03, 0.04, 0.11, 0.17, 0.205)],
                  [0.066, 0.082, 0.082, 0.066, 0.036], [0.036, 0.038, 0.036, 0.030, 0.018], segs=10,
                  linhas=[R("pele")] * 4, ref=(0, 1, 0))
        suave(pe)
        add("corpo", pe, 0.010)
        for dx in (-0.042, 0.0, 0.042):
            g = espinho("garra", (xp + dx * 0.9, 0.034, 0.192), (dx * 1.4, -0.08, 1.0), 0.060, 0.018, R("chifre"),
                        segs=6)
            add("corpo", g, 0.006)
        # greva (bracelete de tornozelo)
        if "greva" in armadura:
            gv = tubo("greva", [(xp, 0.085, 0.036), (xp, 0.10, 0.036), (xp, 0.115, 0.036)], [0.072, 0.080, 0.070],
                      [0.070, 0.078, 0.068], segs=12, linhas=[metal, metal], tampa0=False, tampa1=False)
            add("acc_corpo", gv, 0.007)

    # ================================================= braços, ombreiras, braceletes, garras
    maos = {}
    for lado in (1, -1):
        cam = [(0.17 * lado, 0.50, 0.0), (0.225 * lado, 0.465, 0.025), (0.262 * lado, 0.415, 0.055),
               (0.282 * lado, 0.36, 0.09), (0.288 * lado, 0.31, 0.125), (0.282 * lado, 0.272, 0.158)]
        r = [0.064, 0.060, 0.056, 0.054, 0.052, 0.040]
        bra = tubo("braco", cam, r, r, segs=10, linhas=[R("pele")] * 5)
        suave(bra)
        add("corpo", bra, 0.010)
        maos[lado] = Vector(cam[-1])
        for k in (-1, 0, 1):
            base = (cam[-1][0], cam[-1][1] - 0.004, cam[-1][2] + 0.024 * k + 0.004)
            g = espinho("garra", base, (0.25 * lado, -0.55, 0.55 + 0.35 * k), 0.058, 0.0165, R("chifre"), segs=6)
            add("corpo", g, 0.006)
        # bracelete no antebraço
        if "bracelete" in armadura:
            ca = caminho_pt(cam, 3.45)
            da = (caminho_pt(cam, 3.7) - caminho_pt(cam, 3.2)).normalized()
            br = tubo("bracelete", [tuple(ca - da * 0.04), tuple(ca), tuple(ca + da * 0.04)], [0.068, 0.076, 0.068],
                      [0.068, 0.076, 0.068], segs=12, linhas=[metal, metal2], tampa0=False, tampa1=False)
            add("acc_mao", br, 0.007)
        # ombreira: domo em anéis + ornamento por skin
        k = cfg["om_k"]
        c0 = Vector((0.185 * lado, 0.525, 0.0))
        dd = Vector((0.92 * lado, 0.38, 0.0)).normalized()
        pts = [tuple(c0 + dd * s) for s in (-0.02, 0.03, 0.075, 0.115, 0.14)]
        rom = [0.092 * k, 0.115 * k, 0.105 * k, 0.068 * k, 0.016]
        om = tubo("ombreira", pts, rom, rom, segs=10, linhas=[metal, metal, metal2, metal2], ref=(0, 0, 1))
        add("acc_mao", om, 0.008)
        estilo = cfg["ombreira"]
        topo = c0 + dd * 0.125 + Vector((0, 0.02, 0.0))
        if estilo in ("placa", "brasa"):
            pont = espinho("ombreira_ponta", tuple(topo), (0.35 * lado, 1.0, 0.1), 0.075 * k, 0.026 * k, R("espinho"),
                           segs=8)
            add("acc_mao", pont, 0.006)
        elif estilo == "espinhos":
            for dv, cmp_ in (((0.45 * lado, 1.0, 0.1), 0.115), ((1.0 * lado, 0.55, 0.0), 0.095), ((0.55 * lado, 0.7, 0.9), 0.08)):
                add("acc_mao", espinho("ombreira_esp", tuple(topo - Vector((0, 0.012, 0))), dv, cmp_, 0.027, R("espinho"),
                                       segs=6), 0.006)
        elif estilo == "cristal":
            for dv, cmp_, rr_, cor in (((0.30 * lado, 1.0, 0.0), 0.15, 0.036, "cristal"), ((0.95 * lado, 0.7, 0.0), 0.11, 0.028, "cristal2"),
                                       ((0.2 * lado, 0.8, 0.8), 0.09, 0.026, "cristal")):
                add("acc_mao", cristal("ombreira_cris", tuple(topo - Vector((0, 0.01, 0))), dv, cmp_, rr_, R(cor)), 0.006)
        elif estilo == "gema":
            gp = tuple(topo + Vector((0, 0.004, 0)))
            gm = tubo("ombreira_gema", [(gp[0], gp[1] - 0.01, gp[2]), (gp[0], gp[1] + 0.012, gp[2]),
                                        (gp[0], gp[1] + 0.045, gp[2])], [0.030, 0.040, 0.004], [0.030, 0.040, 0.004], segs=6,
                      linhas=[R("gema" if lado > 0 else "gema2")] * 2)
            add("acc_mao", gm, 0.006)
        if cfg.get("cotovelos"):
            ce = caminho_pt(cam, 2.0)
            add("acc_mao", espinho("cotovelo", tuple(ce), (0.9 * lado, 0.2, -0.7), 0.085, 0.024, R("espinho"), segs=6), 0.006)

    # ================================================= nadadeiras de bochecha
    for lado in (1, -1):
        for (a, b, c, esc) in (((0.19, 0.79, 0.0), (0.265, 0.80, -0.06), (0.35, 0.83, -0.12), 1.0),
                               ((0.17, 0.725, 0.0), (0.225, 0.715, -0.05), (0.285, 0.715, -0.09), 0.6)):
            pts = [(a[0] * lado, a[1], a[2]), (b[0] * lado, b[1], b[2]), (c[0] * lado, c[1], c[2])]
            ore = tubo("bochecha", pts, [0.052 * esc, 0.036 * esc, 0.004], [0.014, 0.011, 0.003], segs=8,
                       linhas=[R("asa")] * 2)
            suave(ore)
            add("corpo", ore, 0.007, head=True)

    # ================================================= chifres
    facetado = skin == "gelo"
    for lado in (1, -1):
        for pts, rr, rows in HORNS[skin]:
            P = [(x * lado, y, z) for x, y, z in pts]
            lin = [R(n) for n in rows] if rows else [R("chifre")] * (len(P) - 1)
            if rows and len(lin) < len(P) - 1:
                lin = lin + [lin[-1]] * (len(P) - 1 - len(lin))
            if facetado:
                ch = tubo("chifre", P, rr, rr, segs=5, linhas=[R("cristal2")] * (len(P) - 1))
                add("corpo", ch, 0.008, head=True)
            else:
                ch = tubo("chifre", P, rr, rr, segs=8, linhas=lin)
                suave(ch)
                add("corpo", ch, 0.009, head=True)
    if cfg["crista"]:
        cr = espinho("crista", (0.0, 0.915, 0.01), (0.0, 1.0, -0.25), 0.095, 0.034, R("chifre"), segs=8)
        add("corpo", cr, 0.008, head=True)
    if True:
        for lado in (1, -1):
            ch = espinho("queixo", (0.125 * lado, 0.685, 0.07), (1.0 * lado, -0.3, 0.25), cfg["queixo"] or 0.05, 0.024,
                         R("chifre"), segs=6)
            add("corpo", ch, 0.007, head=True)
    if cfg.get("diadema"):
        # diadema de ouro: 3 pontas na frente da testa com gema central
        for dx, h_, inc_ in ((-0.075, 0.075, -0.25), (0.0, 0.105, 0.0), (0.075, 0.075, 0.25)):
            pnt, nn = projetar(bvh_cabeca, dx, 0.918, 0.0)
            add("corpo", espinho("diad", tuple(pnt + Vector((0, 0.0, 0.0))), (inc_, 1.0, 0.25), h_, 0.026, metal, segs=6),
                0.006, head=True)
        pg, ng = projetar(bvh_cabeca, 0.0, 0.915, 0.012)
        add("corpo", decal("gema_testa", bvh_cabeca, 0.0, 0.905, (0.030, 0.034, 0.020), R("gema2"), aprof=0.0), 0.0, True, True)
    if cfg.get("tufo"):
        # chamas em tufo entre os chifres (fogo)
        for dx, h_, inc_, w_ in ((-0.055, 0.14, -0.3, 0.036), (0.0, 0.19, 0.0, 0.042), (0.055, 0.14, 0.3, 0.036)):
            f = chama("tufo", (dx, 0.915, 0.02), h_, w_, R("fogo_a"), inclin=inc_, torcer=inc_ * 0.5)
            add("acc_cabeca", f, 0.007)
        add("acc_cabeca", chama("tufo_i", (0.0, 0.917, 0.036), 0.11, 0.022, R("fogo_b")), 0.0)

    # ================================================= asas grandes
    asa_ = ASAS[skin]
    veio_row = R(cfg["veio_asa"])
    for lado in (1, -1):
        def Mx(p):
            return (p[0] * lado, p[1], p[2])
        Rr, Wr, A = asa_["raiz"], asa_["pulso"], asa_["inner"]
        tips = asa_["pontas"]
        perim = [Mx(t) for t in tips] + [Mx(A), Mx((Rr[0] + 0.03, Rr[1] - 0.03, Rr[2] - 0.02))]
        Wm = Mx(Wr)
        nseg = len(perim) - 1
        per = 3

        def mem(s, t, perim=perim, Wm=Wm, nseg=nseg, tips=tips):
            sg = s * nseg
            i = min(int(sg), nseg - 1)
            u = sg - i
            a, b = Vector(perim[i]), Vector(perim[i + 1])
            p = a.lerp(b, u)
            sag = asa_["sag"] * math.sin(math.pi * u) * (1.0 if i < len(tips) - 1 else 0.35)
            p = p + (Vector(Wm) - p) * sag
            q = Vector(Wm) + (p - Vector(Wm)) * t
            q.z += 0.02 * math.sin(math.pi * t) * math.sin(math.pi * s)
            return tuple(q)
        me = folha("membrana", mem, nseg * per, 3, R("asa"))
        solidify(me, 0.008)
        bevel(me, 0.0025)
        aplicar(me)
        add("corpo", me, 0.007)
        Rm, cot = Vector(Mx(Rr)), Vector(Mx(asa_["cot"]))
        ab = tubo("asa_osso", [tuple(Rm), tuple(cot), tuple(Vector(Wm))], [0.048, 0.036, 0.030], [0.048, 0.036, 0.030],
                  segs=8, linhas=[R("osso")] * 2)
        suave(ab)
        add("corpo", ab, 0.007)
        for t in tips:
            tm = Vector(Mx(t))
            dd = tm - Vector(Wm)
            mid = Vector(Wm).lerp(tm, 0.5) + Vector((-dd.y, 0, 0)) * 0.05
            dedo = tubo("asa_dedo", [tuple(Wm), tuple(mid), tuple(tm)], [0.029, 0.020, 0.006], [0.029, 0.020, 0.006],
                        segs=7, linhas=[R("osso")] * 2)
            add("corpo", dedo, 0.005)
        gp = espinho("asa_garra", tuple(Vector(Wm) + Vector((0.01 * lado, 0.015, 0.01))), (0.3 * lado, 0.7, 1.0), 0.075,
                     0.025, R("chifre"), segs=6)
        add("corpo", gp, 0.006)
        # veios (nervuras) no meio de cada gomo da membrana
        for i in range(len(tips) - 1):
            s = (i + 0.5) / nseg
            ln = [tuple(Vector(mem(s, t))) for t in (0.22, 0.45, 0.68, 0.84)]
            vr = [0.024, 0.024, 0.020, 0.010]
            v = tubo("veio_asa", ln, vr, vr, segs=6, linhas=[veio_row] * 3)
            uv_const(v)
            add("corpo", v, 0.0, True)

    # ================================================= cauda com ponta afiada
    tp = [(0.0, 0.22, -0.08), (0.0, 0.17, -0.2), (0.02, 0.13, -0.34), (0.07, 0.117, -0.48), (0.15, 0.135, -0.60),
          (0.235, 0.18, -0.67), (0.30, 0.255, -0.68)]
    tr = [0.105, 0.096, 0.080, 0.065, 0.050, 0.037, 0.022]
    cauda = tubo("cauda", tp, tr, tr, segs=10, linhas=[R("pele")] * 6)
    suave(cauda)
    add("corpo", cauda, 0.011)
    tip = Vector(tp[-1])
    tdir = (Vector(tp[-1]) - Vector(tp[-2])).normalized()
    estilo_c = cfg["cauda"]
    if estilo_c == "cristais":
        for dv, cmp_, rr_, cor in (((0.4, 1.0, 0.0), 0.20, 0.052, "cristal"), ((0.9, 0.55, 0.0), 0.15, 0.040, "cristal2"),
                                   ((-0.2, 0.9, 0.6), 0.13, 0.036, "cristal"), ((0.7, 1.0, -0.6), 0.11, 0.030, "cristal2")):
            add("acc_corpo", cristal("cris_cauda", tuple(tip - tdir * 0.01), dv, cmp_, rr_, R(cor)), 0.007)
    else:
        L, Wd = cfg["cauda_tam"]
        sp, b, side = ponta_cauda(tip, tdir, L, Wd, FORMAS[estilo_c], R("lamina"))
        solidify(sp, 0.034 if estilo_c == "lamina" else 0.030)
        bevel(sp, 0.006)
        aplicar(sp)
        add("acc_corpo", sp, 0.007)
        nerv = tubo("lamina_veio", [tuple(b + tdir * 0.03), tuple(b + tdir * 0.5 * L), tuple(b + tdir * 0.9 * L)],
                    [0.022, 0.026, 0.008], [0.022, 0.026, 0.008], segs=6, linhas=[R("lamina2")] * 2)
        uv_const(nerv)
        add("acc_corpo", nerv, 0.0, True)
        if cfg["chama_cauda"]:
            base = tuple(b + tdir * L * 0.92)
            for dx, h, w, inc_, tor in ((0.0, 0.36, 0.088, 0.0, -0.2), (-0.075, 0.22, 0.058, -0.35, -0.25),
                                         (0.078, 0.24, 0.060, 0.4, 0.3)):
                f = chama("lingua", (base[0] + dx, base[1], base[2]), h * 1.15, w, R("fogo_a"), inclin=inc_, torcer=tor)
                add("acc_corpo", f, 0.009)
            add("acc_corpo", chama("miolo", (base[0], base[1] + 0.002, base[2] + 0.03), 0.25, 0.05, R("fogo_b"),
                                   torcer=-0.15), 0.0)

    # ================================================= espinhos / cristais dorsais
    est_d, comp_d, rai_d, k_d = cfg["dorsal"]
    ysd = [(0.88, 1.3), (0.80, 1.4), (0.72, 1.2), (0.52, 1.1), (0.44, 1.1), (0.36, 1.0), (0.28, 0.9)]
    for yy, k in ysd:
        p, n = projetar_atras(bvh_costas, 0.0, yy)
        cab_ = yy > 0.62
        d = unit(n * (0.55 if cab_ else 0.8) + Vector((0, 1.0, 0)))
        if est_d == "cristal":
            e = cristal("dorsal", tuple(p), d, comp_d * k * k_d, rai_d * k * 0.95, R("cristal" if yy < 0.7 else "cristal2"))
        else:
            e = espinho("dorsal", tuple(p), d, comp_d * k * k_d, rai_d * k * k_d, R("espinho"), segs=7)
        add("corpo", e, 0.006, head=cab_)
    for i in range(2, 6):
        p = Vector(tp[i]) + Vector((0, tr[i] * 0.85, 0))
        k = 1.0 - 0.14 * i
        dv = Vector((0, 1.0, 0.1)).normalized()
        if est_d == "cristal":
            e = cristal("dorsal_c", tuple(p), dv, comp_d * 1.2 * k, rai_d * k * 1.1, R("cristal"))
        else:
            e = espinho("dorsal_c", tuple(p), dv, 0.085 * k * k_d, 0.026 * k, R("espinho"), segs=7)
        add("corpo", e, 0.006)
    if cfg.get("cristais_costas"):
        # cristais grandes atrás dos ombros (gelo)
        for lado in (1, -1):
            p, n = projetar_atras(bvh_costas, 0.10 * lado, 0.56)
            add("corpo", cristal("cris_costas", tuple(p), (0.35 * lado, 1.0, -0.35), 0.16, 0.040, R("cristal2")), 0.007)
            p, n = projetar_atras(bvh_costas, 0.075 * lado, 0.40)
            add("corpo", cristal("cris_costas", tuple(p), (0.45 * lado, 1.0, -0.4), 0.11, 0.032, R("cristal")), 0.007)
    if cfg.get("colar_espinhos"):
        for kk in range(7):
            a = math.radians(-72 + kk * 24)
            pos = (0.155 * math.sin(a), 0.60, 0.125 * math.cos(a) + 0.02)
            dv = (math.sin(a) * 0.9, 0.35, math.cos(a) * 0.9 + 0.2)
            add("acc_corpo", espinho("colar", pos, dv, 0.07, 0.022, R("espinho"), segs=6), 0.006)
    if cfg.get("punho_fogo"):
        for lado in (1, -1):
            c = maos[lado] + Vector((0.0, 0.035, 0.03))
            for dx, h_, w_, inc_ in ((0.0, 0.17, 0.040, 0.0), (-0.032 * lado, 0.10, 0.028, -0.35 * lado), (0.032 * lado, 0.11, 0.028, 0.35 * lado)):
                add("acc_mao", chama("brasa", (c.x + dx, c.y, c.z), h_, w_, R("fogo_a"), inclin=inc_), 0.006)
            add("acc_mao", chama("brasa_i", (c.x, c.y + 0.002, c.z + 0.016), 0.09, 0.02, R("fogo_b")), 0.0)
    # ================================================= rosto: narinas, presas, veios
    for lado in (1, -1):
        add("corpo", decal("narina", bvh_cara, 0.020 * lado, 0.728, (0.012, 0.010, 0.012), R("preto")), 0.0, True, True)
        zf = 0.285
        yf_ = yc0 + inc * (zf - z0)
        pr = espinho("presa", (0.066 * lado, yf_ + 0.012, zf), (0.05 * lado, -1.0, 0.25), 0.056, 0.016, R("branco"), segs=6)
        add("corpo", pr, 0.0045, head=True)
    if cfg["veios_corpo"]:
        for lado in (1, -1):
            add("corpo", risco("veio_testa", bvh_cabeca, [(0.03 * lado, 0.925), (0.065 * lado, 0.955), (0.10 * lado, 0.965)],
                               0.0075, R("veio"), 0.002, segs=5), 0.0, True, True)
        bvh_tudo = bvh_de(*[ob for ob, t in partes["corpo"] if ob.name.startswith(("tronco", "braco", "perna", "cranio"))])
        for lado in (1, -1):
            add("corpo", risco("veio_peito", bvh_tudo, [(0.060 * lado, 0.515), (0.105 * lado, 0.50), (0.140 * lado, 0.455),
                                                           (0.150 * lado, 0.40)], 0.017, R("veio"), 0.002, segs=6), 0.0, True)
            add("corpo", risco("veio_braco", bvh_tudo, [(0.245 * lado, 0.455), (0.268 * lado, 0.405), (0.284 * lado, 0.35),
                                                           (0.288 * lado, 0.31)], 0.017, R("veio"), 0.002, segs=6), 0.0, True)
            add("corpo", risco("veio_coxa", bvh_tudo, [(0.105 * lado, 0.235), (0.118 * lado, 0.185), (0.125 * lado, 0.14)],
                               0.017, R("veio"), 0.002, segs=6), 0.0, True)

    for lado in (1, -1):
        p, n = projetar(bvh_cara, 0.112 * lado, 0.838, 0.0)
        olhos_def.append((lado, p, n))
    global ESC_CAB
    ESC_CAB = 1.22
    D.ESC_CAB = ESC_CAB
    # postura de guardião: cabeça mais baixa e adiantada
    dh = Vector((0.0, -0.022, 0.05))
    vistos = set()
    for ob in list(D.HEAD_OBS) + [o for o, _ in partes["acc_cabeca"]] + [o for o, _ in partes["mandibula"]]:
        if ob.name in vistos:
            continue
        vistos.add(ob.name)
        for v in ob.data.vertices:
            v.co = V(G(v.co) + dh)
    olhos_def[:] = [(l, p + dh, n) for l, p, n in olhos_def]
    D.DOBRADICA["p"] = D.DOBRADICA["p"] + dh
    piv = D.escalar_cabeca(partes, olhos_def, ESC_CAB, (0.0, 0.60, 0.0))
    D.DOBRADICA["p"] = D.cabeca_ponto(D.DOBRADICA["p"], ESC_CAB, piv)
    return partes, olhos_def, cfg


def gerar(dragao, skin, pasta, verbose=False):
    iniciar(dragao)
    D.preparar_paleta_cache = D.preparar_paleta(skin)
    D.criar_olhos = criar_olhos
    partes, olhos_def, cfg = construir(skin, verbose)
    import pathlib
    saida = pathlib.Path(pasta) / f"dragao_{skin}.glb"
    D.normalizar_e_montar(skin, partes, olhos_def, cfg, saida, verbose)
    return saida
