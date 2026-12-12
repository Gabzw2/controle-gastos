"""Boca do pato (mandíbula móvel + cavidade) compartilhada por pato.py e construir_psicopato.py.

Contrato com o esqueleto/app (mesmo de todas as espécies com bico):
- `mandibula`: objeto separado, origem (pivô) na dobradiça (fundo da boca), fechada por padrão; abrir = girar em X (+) até ~25°.
- `contorno_mandibula`: casco da mandíbula, FILHO de `mandibula`.
- cavidade escura + língua: ficam em `pato_corpo`, escondidas dentro do bico/mandíbula com a boca fechada.
- o teto do bico de cima (faces voltadas para baixo) e o piso da mandíbula (faces voltadas para cima) são pintados de
  "boca": fechada, vira só um fio escuro entre os bicos (linha da boca); aberta, mostra o interior.
"""
import bpy
from mathutils import Vector

import construir_psicopato as P

# z (relativo ao cabeça, do bico original) e a altura da fenda (face de baixo do bico de cima), relativos a c
ZU = [0.085, 0.140, 0.205, 0.270, 0.325, 0.345]
FENDA = [-0.112, -0.112, -0.113, -0.118, -0.127, -0.129]


def fenda(zr):
    """y (relativo a c) da face de baixo do bico de cima em z cru `zr` (0.085..0.345)."""
    zr = min(max(zr, ZU[0]), ZU[-1])
    for i in range(len(ZU) - 1):
        if zr <= ZU[i + 1]:
            t = (zr - ZU[i]) / (ZU[i + 1] - ZU[i])
            return P.lerp(FENDA[i], FENDA[i + 1], t)
    return FENDA[-1]


def pintar_teto(ob, row_boca, lim=-0.35, xmax=0.060):
    """Teto da boca: só a faixa central do fundo do bico de cima (a parte que fica sobre a mandíbula)."""
    for p in ob.data.polygons:
        if P.G(p.normal).y < lim and abs(p.center.x) < xmax:
            p.material_index = row_boca


def construir(c, dz, k, w, add, R, mand_largura=1.0):
    """Cria mandíbula (grupo "mand") e cavidade/língua (grupo "corpo"). `add(grupo, ob, t)` registra a peça;
    `R(nome)` devolve a linha da paleta. k = alongamento do bico em z, w = largura, dz = base do bico.
    Devolve o pivô (x, y, z) em coordenadas cruas."""
    def Z(zr):
        return dz + (zr - 0.085) * k

    laranja, boca, lingua = R("laranja"), R("boca"), R("lingua")
    # ---- mandíbula: placa grossa que cobre a fenda; topo um pouco por dentro do bico de cima
    zm = [0.085, 0.130, 0.190, 0.250, 0.300, 0.327]
    th = [0.025, 0.024, 0.021, 0.017, 0.012, 0.007]    # meia espessura
    wx = [0.064, 0.078, 0.090, 0.090, 0.074, 0.042]    # meia largura
    cam = [(0, c + fenda(z) + 0.004 - t, Z(z)) for z, t in zip(zm, th)]
    rx = [a * w * mand_largura for a in wx]
    md = P.tubo("mandibula", cam, rx, th, segs=14, linhas=[laranja] * 5)
    P.subdiv(md, 1); P.aplicar(md)
    for p in md.data.polygons:                      # piso da mandíbula = interior da boca
        if P.G(p.normal).y > 0.30 and abs(p.center.x) < 0.075 * w:
            p.material_index = boca
    add("mand", md, 0.010)
    # ---- cavidade escura (fica por dentro do bico/mandíbula quando fechada)
    zc = [0.080, 0.130, 0.185, 0.230]
    cx = [0.050, 0.058, 0.052, 0.034]
    cz = [0.020, 0.022, 0.019, 0.011]
    cav = P.tubo("cavidade", [(0, c + fenda(z) - 0.002, Z(z)) for z in zc], [a * w for a in cx], cz, segs=14,
                 linhas=[boca] * 3)
    P.subdiv(cav, 1); P.aplicar(cav)
    add("corpo", cav, 0.0)
    # ---- língua rosada (aparece abaixo da cavidade quando a mandíbula desce)
    zl = [0.100, 0.135, 0.175, 0.215, 0.240]
    lx = [0.014, 0.030, 0.034, 0.026, 0.010]
    lz = [0.007, 0.012, 0.012, 0.010, 0.005]
    lg = P.tubo("lingua", [(0, c + fenda(z) - 0.020, Z(z)) for z in zl], [a * w for a in lx], lz, segs=10,
                linhas=[lingua] * 4)
    P.subdiv(lg, 1); P.aplicar(lg)
    add("corpo", lg, 0.0)
    return (0.0, c + fenda(0.085) - 0.004, Z(0.085))
