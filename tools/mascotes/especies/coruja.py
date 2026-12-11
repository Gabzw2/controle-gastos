"""Espécie Coruja: redondinha, olhos enormes, discos faciais claros."""

ESPECIE = {"id": "coruja", "nome": "Coruja"}

import numpy as np
import trimesh


def _el(m, pos, radii, color, sub=2, rot=(0, 0, 0), **kw):
    """Elipsoide de baixa resolução (sub 1=80, 2=320, 3=1280 triângulos)."""
    g = trimesh.creation.icosphere(subdivisions=sub, radius=1.0)
    g.apply_scale(radii)
    return m._add(g, color, pos, rot, **kw)


def _el2(m, pos, radii, color, sub=2, rot=(0, 0, 0), **kw):
    """Elipsoide espelhado em X."""
    _el(m, pos, radii, color, sub, rot, **kw)
    _el(m, (-pos[0], pos[1], pos[2]), radii, color, sub, (rot[0], -rot[1], -rot[2]), **kw)


def _rbox(m, pos, size, color, rot=(0, 0, 0), **kw):
    g = trimesh.creation.icosphere(subdivisions=2, radius=1.0)
    v = np.sign(g.vertices) * np.abs(g.vertices) ** 0.45
    g.vertices = v / np.abs(v).max(axis=0)
    g.apply_scale(np.array(size) / 2.0)
    return m._add(g, color, pos, rot, **kw)


BICO = "#FFA726"


def _base(m, corpo="#8D6E63", barriga="#D7B899", disco="#F5E6D0", asa="#6D4C41",
          olho="#2B1B12", pe=BICO, tufo=None, galho=True):
    tufo = tufo or asa
    # corpo e cabeça
    m.ellipsoid((0, 0.40, 0), (0.36, 0.38, 0.32), corpo)
    m.ellipsoid((0, 0.43, 0.12), (0.26, 0.30, 0.22), barriga)
    m.ellipsoid((0, 0.76, 0.0), (0.42, 0.33, 0.36), corpo)
    # tufos de orelha
    m.mirror_x(m.cone, (0.24, 0.96, 0.0), 0.10, 0.2, tufo, rot=(0, 0, -25), sections=12)
    # discos faciais
    _el2(m, (0.17, 0.77, 0.27), (0.19, 0.19, 0.10), disco)
    # olhos
    _el2(m, (0.17, 0.78, 0.34), (0.11,)*3, olho)
    _el2(m, (0.20, 0.82, 0.43), (0.035,)*3, "#FFFFFF", 1)
    _el2(m, (0.14, 0.75, 0.435), (0.018,)*3, "#FFFFFF", 1)
    # bico
    m.cone((0, 0.66, 0.33), 0.06, 0.12, BICO, rot=(90, 0, 0), sections=12)
    # asas
    _el2(m, (0.35, 0.40, -0.02), (0.10, 0.28, 0.20), asa, 2, (0, 0, 12))
    # pés
    _el2(m, (0.12, 0.03, 0.14), (0.09, 0.04, 0.12), pe, 1)
    # cauda
    _el(m, (0, 0.14, -0.30), (0.16, 0.10, 0.10), asa)
    if galho:
        m.cylinder((0, -0.02, 0.0), 0.05, 0.9, "#5D4037", rot=(0, 0, 90), sections=12)


def _skin_classico(m):
    _base(m)
    # peito pintadinho
    for x, y in [(-0.08, 0.5), (0.08, 0.5), (0.0, 0.40), (-0.12, 0.34), (0.12, 0.34)]:
        _el(m, (x, y, 0.33), (0.03, 0.02, 0.012), "#A1887F", 1)


def _skin_contadora(m):
    _base(m, corpo="#8D6E63", barriga="#E8D5B7")
    # óculos redondos
    m.mirror_x(m.torus, (0.17, 0.78, 0.43), 0.125, 0.018, "#212121", rot=(90, 0, 0))
    m.box((0, 0.79, 0.44), (0.07, 0.02, 0.02), "#212121")
    # gravata
    _el2(m, (0.05, 0.60, 0.33), (0.05, 0.04, 0.03), "#C62828", 1, (0, 0, 25))
    _el(m, (0, 0.43, 0.345), (0.04, 0.14, 0.02), "#C62828")
    _el(m, (0, 0.60, 0.345), (0.03,)*3, "#8E0000", 1)
    # calculadora na asa
    _rbox(m, (0.31, 0.30, 0.30), (0.20, 0.26, 0.05), "#37474F", rot=(0, -20, 0))
    _rbox(m, (0.31, 0.36, 0.33), (0.15, 0.09, 0.02), "#A5D6A7", rot=(0, -20, 0))
    for i in range(2):
        for j in range(3):
            _el(m, (0.265 + 0.04 * j, 0.29 - 0.05 * i, 0.33), (0.014,)*3, "#FFEB3B", 1)


def _skin_noturna(m):
    _base(m, corpo="#283593", barriga="#5C6BC0", disco="#C5CAE9", asa="#1A237E",
          olho="#0D1033", pe="#FFD54F")
    # lua crescente na barriga
    _el(m, (0.0, 0.46, 0.35), (0.12,)*3, "#FFF59D")
    _el(m, (0.06, 0.49, 0.38), (0.11,)*3, "#5C6BC0")
    # estrelinhas
    for x, y in [(-0.16, 0.34), (0.15, 0.55), (-0.12, 0.58)]:
        _el(m, (x, y, 0.35), (0.018,)*3, "#FFF59D", 1)
    _el(m, (0.0, 1.03, 0.12), (0.03,)*3, "#FFF59D", 1)


def _skin_feiticeira(m):
    _base(m, corpo="#6A4C93", barriga="#B39DDB", disco="#EDE7F6", asa="#4A2C7A",
          olho="#1B0F2E", tufo="#4A2C7A")
    # capa
    _el(m, (0, 0.38, -0.12), (0.40, 0.40, 0.20), "#4A148C", 3)
    _el(m, (0, 0.62, 0.30), (0.045,)*3, "#FFD54F", 1)
    # chapéu pontudo
    m.cylinder((0, 0.98, 0.0), 0.40, 0.04, "#4A148C", sections=24)
    m.cone((0, 0.99, 0.0), 0.27, 0.34, "#6A1B9A", rot=(-8, 0, 0), sections=24)
    m.cylinder((0, 1.03, 0.0), 0.275, 0.05, "#FFD54F", sections=24)
    _el(m, (0, 1.34, -0.04), (0.03,)*3, "#FFD54F", 1)
    # varinha na asa
    m.limb((0.40, 0.30, 0.2), (0.50, 0.58, 0.28), 0.015, "#5D4037")
    _el(m, (0.50, 0.60, 0.28), (0.035,)*3, "#FFEE58", 1)


def _skin_neve(m):
    _base(m, corpo="#F5F5F5", barriga="#FFFFFF", disco="#FFFFFF", asa="#E0E0E0",
          olho="#1C1C1C", pe="#FFB74D", tufo="#E0E0E0")
    # pintinhas pretas na superfície da cabeça e do corpo
    for x, y, c, r in [(-0.2, 0.93, (0, 0.76, 0.0), (0.42, 0.33, 0.36)), (0.22, 0.94, (0, 0.76, 0.0), (0.42, 0.33, 0.36)),
                       (0.0, 1.0, (0, 0.76, 0.0), (0.42, 0.33, 0.36)), (-0.33, 0.8, (0, 0.76, 0.0), (0.42, 0.33, 0.36)),
                       (0.33, 0.8, (0, 0.76, 0.0), (0.42, 0.33, 0.36)),
                       (-0.28, 0.35, (0, 0.40, 0.0), (0.36, 0.38, 0.32)), (0.27, 0.3, (0, 0.40, 0.0), (0.36, 0.38, 0.32)),
                       (-0.2, 0.2, (0, 0.40, 0.0), (0.36, 0.38, 0.32)), (0.18, 0.18, (0, 0.40, 0.0), (0.36, 0.38, 0.32)),
                       (0.31, 0.5, (0, 0.40, 0.0), (0.36, 0.38, 0.32)), (-0.3, 0.52, (0, 0.40, 0.0), (0.36, 0.38, 0.32))]:
        q = 1 - ((x - c[0]) / r[0]) ** 2 - ((y - c[1]) / r[1]) ** 2
        z = c[2] + r[2] * max(q, 0) ** 0.5
        _el(m, (x, y, z), (0.05, 0.04, 0.025), "#37474F", 1)
    # cachecol
    m.torus((0, 0.56, 0.03), 0.28, 0.065, "#E53935", rot=(0, 0, 0))
    _rbox(m, (0.15, 0.43, 0.335), (0.10, 0.22, 0.05), "#E53935", rot=(0, 0, 8))
    _rbox(m, (0.15, 0.36, 0.34), (0.10, 0.03, 0.052), "#FFFFFF", rot=(0, 0, 8))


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
