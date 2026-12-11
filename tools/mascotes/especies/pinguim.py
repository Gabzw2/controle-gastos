"""Espécie Pinguim: gordinho preto, barriga branca, bico e pés laranja."""
ESPECIE = {"id": "pinguim", "nome": "Pinguim"}

import trimesh


def _lowpoly(m):
    """Esferas/elipsoides com menos triângulos (sub=2 por padrão; sub=3 nas peças grandes)."""
    def ellipsoid(pos, radii, color, rot=(0, 0, 0), sub=2, **kw):
        g = trimesh.creation.icosphere(subdivisions=sub, radius=1.0)
        g.apply_scale(radii)
        return m._add(g, color, pos, rot, **kw)

    def sphere(pos, r, color, sub=2, **kw):
        return ellipsoid(pos, (r, r, r), color, sub=sub, **kw)
    m.ellipsoid, m.sphere = ellipsoid, sphere


PRETO = "#263238"
BRANCO = "#FAFAFA"
LARANJA = "#FF9800"


def _base(m, corpo=PRETO, barriga=BRANCO, bico=LARANJA, olhos=True):
    _lowpoly(m)
    m.ellipsoid((0, 0.36, 0), (0.33, 0.36, 0.29), corpo, sub=3)                  # corpo
    m.ellipsoid((0, 0.34, 0.08), (0.24, 0.29, 0.24), barriga, sub=3)             # barriga
    m.sphere((0, 0.76, 0.02), 0.28, corpo, sub=3)                                # cabeça
    m.ellipsoid((0, 0.72, 0.12), (0.2, 0.17, 0.2), barriga, sub=3)               # rosto branco
    if olhos:
        m.mirror_x(m.sphere, (0.095, 0.8, 0.285), 0.05, "#FFFFFF")
        m.mirror_x(m.sphere, (0.095, 0.8, 0.325), 0.03, "#212121")
        m.mirror_x(m.sphere, (0.105, 0.81, 0.352), 0.01, "#FFFFFF")
    m.ellipsoid((0, 0.72, 0.33), (0.075, 0.04, 0.08), bico)                  # bico
    m.mirror_x(m.ellipsoid, (0.15, 0.66, 0.27), (0.035, 0.03, 0.02), "#FF8A80")  # bochechas
    # nadadeiras
    m.mirror_x(m.ellipsoid, (0.35, 0.36, 0.0), (0.06, 0.2, 0.12), corpo, rot=(0, 0, 18))
    # pés
    m.mirror_x(m.ellipsoid, (0.12, 0.025, 0.14), (0.1, 0.035, 0.14), bico)


def _classico(m):
    _base(m)


def _imperador(m):
    _base(m)
    # capa vermelha nas costas, presa por colar dourado
    m.ellipsoid((0, 0.33, -0.17), (0.38, 0.37, 0.12), "#C62828", sub=3)
    m.torus((0, 0.57, 0.0), 0.25, 0.04, "#FFD54F", rot=(0, 0, 0), metallic=0.5, roughness=0.35)
    m.sphere((0, 0.55, 0.26), 0.04, "#FFD54F", metallic=0.5, roughness=0.35)
    # coroa dourada
    m.cylinder((0, 1.02, 0.02), 0.15, 0.08, "#FFD54F", metallic=0.5, roughness=0.35)
    for i, x in enumerate((-0.11, 0, 0.11)):
        m.cone((x, 1.05, 0.02), 0.045, 0.1, "#FFD54F", metallic=0.5, roughness=0.35)
        m.sphere((x, 1.16, 0.02), 0.022, "#E53935")
    # mancha amarela de imperador
    m.mirror_x(m.ellipsoid, (0.15, 0.68, 0.2), (0.05, 0.07, 0.04), "#FFCA28")


def _surfista(m):
    _base(m, olhos=False)
    # óculos escuros
    m.mirror_x(m.ellipsoid, (0.1, 0.81, 0.3), (0.08, 0.06, 0.04), "#111111", roughness=0.2)
    m.box((0, 0.82, 0.32), (0.1, 0.018, 0.02), "#111111")
    m.mirror_x(m.sphere, (0.12, 0.83, 0.335), 0.012, "#80DEEA")
    # bermuda florida
    m.ellipsoid((0, 0.19, 0), (0.37, 0.16, 0.34), "#00ACC1", sub=3)
    m.mirror_x(m.sphere, (0.17, 0.2, 0.3), 0.045, "#FF4081")
    m.sphere((-0.02, 0.14, 0.32), 0.04, "#FFEB3B")
    m.sphere((0.03, 0.22, 0.31), 0.035, "#FF4081")
    m.sphere((-0.14, 0.12, 0.3), 0.035, "#FFEB3B")
    # prancha nas costas
    m.ellipsoid((0.05, 0.5, -0.32), (0.2, 0.5, 0.04), "#FF7043", rot=(-6, 0, 14))
    m.ellipsoid((0.05, 0.5, -0.36), (0.04, 0.5, 0.01), "#FFFFFF", rot=(-6, 0, 14))


def _nerd(m):
    _base(m)
    # óculos grandes
    for s in (1, -1):
        m.torus((s * 0.1, 0.8, 0.32), 0.075, 0.014, "#37474F", rot=(90, 0, 0))
    m.box((0, 0.81, 0.335), (0.06, 0.016, 0.016), "#37474F")
    # gravata
    m.box((0, 0.58, 0.255), (0.07, 0.04, 0.03), "#C62828")
    m.ellipsoid((0, 0.46, 0.3), (0.045, 0.14, 0.02), "#C62828")
    # protetor de bolso com canetas
    m.box((-0.13, 0.42, 0.29), (0.1, 0.1, 0.02), "#90CAF9")
    m.limb((-0.15, 0.46, 0.3), (-0.15, 0.5, 0.3), 0.01, "#E53935")
    # calculadora na nadadeira
    m.box((0.4, 0.28, 0.1), (0.16, 0.1, 0.22), "#455A64", rot=(0, 0, 0))
    m.box((0.4, 0.34, 0.1), (0.12, 0.035, 0.18), "#A5D6A7")
    for dx in (-0.04, 0.0, 0.04):
        for dz in (0.05, 0.12):
            m.sphere((0.4 + dx, 0.31, dz + 0.05), 0.013, "#FFB74D")


def _natal(m):
    _base(m)
    # gorro vermelho com pompom
    m.sphere((0, 0.97, 0.0), 0.25, "#D32F2F", sub=3)
    m.torus((0, 0.935, 0.0), 0.255, 0.045, "#FAFAFA", rot=(-8, 0, 0))
    m.cone((-0.08, 1.14, -0.04), 0.12, 0.2, "#D32F2F", rot=(0, 0, 40))
    m.sphere((-0.2, 1.3, -0.04), 0.055, "#FAFAFA")
    # cachecol listrado
    m.torus((0, 0.52, 0.02), 0.23, 0.065, "#2E7D32", rot=(-5, 0, 0))
    m.torus((0.0, 0.52, 0.02), 0.235, 0.02, "#D32F2F", rot=(-5, 0, 0))
    m.box((0.12, 0.38, 0.23), (0.09, 0.22, 0.03), "#2E7D32", rot=(0, 0, -8))
    m.box((0.125, 0.3, 0.24), (0.09, 0.03, 0.032), "#D32F2F", rot=(0, 0, -8))


SKINS = [
    {"id": "classico", "nome": "Pinguim", "personalidade": "fofo", "build": _classico,
     "descricao": "Guarda cada moedinha no gelo para o dia de chuva."},
    {"id": "imperador", "nome": "Pinguim Imperador", "personalidade": "nobre", "build": _imperador,
     "descricao": "Reina sobre o orçamento com coroa de ouro e pulso firme."},
    {"id": "surfista", "nome": "Pinguim Surfista", "personalidade": "descolado", "build": _surfista,
     "descricao": "Pega onda, mas nunca deixa o saldo afundar."},
    {"id": "nerd", "nome": "Pinguim Nerd", "personalidade": "nerd", "build": _nerd,
     "descricao": "Calcula juros compostos até no sono."},
    {"id": "natal", "nome": "Pinguim Noel", "personalidade": "festivo", "build": _natal,
     "descricao": "Lembra que presente bom cabe no orçamento."},
]
