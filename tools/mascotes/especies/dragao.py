"""Espécie Dragão: dragãozinho filhote de RPG, sentado, estilo toy."""
import math

import trimesh
from lib3d import Mascot, _rgba
from trimesh.visual.material import PBRMaterial


class _Lite:
    """Proxy do Mascot com esferas/cápsulas de menos triângulos (limite de 15 mil)."""

    def __init__(self, m):
        self._m = m

    def __getattr__(self, k):
        return getattr(self._m, k)

    def sphere(self, pos, r, color, **kw):
        sub = 1 if r < 0.05 else 2
        return self._m._add(trimesh.creation.icosphere(subdivisions=sub, radius=r), color, pos, **kw)

    def ellipsoid(self, pos, radii, color, rot=(0, 0, 0), **kw):
        mesh = trimesh.creation.icosphere(subdivisions=2, radius=1.0)
        mesh.apply_scale(radii)
        return self._m._add(mesh, color, pos, rot, **kw)

    def limb(self, a, b, r, color, **kw):
        import numpy as np
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        ln = float(np.linalg.norm(d))
        mesh = trimesh.creation.capsule(height=max(ln, 1e-4), radius=r, count=[8, 8])
        mesh.apply_transform(trimesh.geometry.align_vectors([0, 0, 1], d / ln))
        mesh.apply_translation((a + b) / 2)
        mesh.visual = trimesh.visual.TextureVisuals(material=PBRMaterial(
            baseColorFactor=_rgba(color), roughnessFactor=kw.get("roughness", 0.6), metallicFactor=0.0))
        self._m.parts.append(mesh)

    def mirror_x(self, fn, *args, **kwargs):
        return Mascot.mirror_x(self, fn, *args, **kwargs)


ESPECIE = {"id": "dragao", "nome": "Dragão"}


def _base(m, corpo, barriga, asa, chifre, olho="#FFFFFF", pupila="#212121", dy=0.0,
          bravo=False, sombrio=False, esp=None):
    """Corpo comum. dy sobe o dragão inteiro (ex.: sentado em moedas)."""
    esp = esp or asa
    P = lambda x, y, z: (x, y + dy, z)
    # pés
    m.mirror_x(m.ellipsoid, P(0.17, 0.07, 0.24), (0.12, 0.08, 0.17), barriga)
    # corpo + barriga
    m.ellipsoid(P(0, 0.40, 0), (0.33, 0.36, 0.30), corpo)
    m.ellipsoid(P(0, 0.37, 0.15), (0.22, 0.29, 0.17), barriga)
    # bracinhos
    m.mirror_x(m.limb, P(0.29, 0.50, 0.12), P(0.23, 0.40, 0.25), 0.06, corpo)
    # cauda com ponta (curva para o lado e para frente)
    m.limb(P(0.0, 0.17, -0.22), P(0.30, 0.11, -0.34), 0.11, corpo)
    m.limb(P(0.30, 0.11, -0.34), P(0.52, 0.12, -0.10), 0.085, corpo)
    m.cone(P(0.52, 0.12, -0.10), 0.09, 0.17, esp, rot=(70, 0, 0))
    # espinhos nas costas
    for i, (y, z, r, h) in enumerate([(0.72, -0.24, 0.07, 0.13), (0.55, -0.30, 0.07, 0.12), (0.38, -0.31, 0.06, 0.10)]):
        m.cone(P(0, y, z), r, h, esp, rot=(-100 + i * 8, 0, 0))
    # asas pequenas
    m.mirror_x(m.ellipsoid, P(0.32, 0.60, -0.19), (0.03, 0.15, 0.14), asa, rot=(-10, 25, -55))
    m.mirror_x(m.ellipsoid, P(0.43, 0.70, -0.24), (0.025, 0.08, 0.07), asa, rot=(-10, 25, -55))
    # cabeça
    m.sphere(P(0, 0.95, 0.06), 0.36, corpo)
    # focinho
    m.ellipsoid(P(0, 0.87, 0.36), (0.19, 0.13, 0.14), barriga)
    m.mirror_x(m.sphere, P(0.06, 0.90, 0.49), 0.024, "#3E2723")
    # olhos
    m.mirror_x(m.sphere, P(0.16, 1.03, 0.32), 0.075, olho)
    m.mirror_x(m.sphere, P(0.16, 1.03, 0.385), 0.045, pupila)
    if sombrio:
        m.mirror_x(m.sphere, P(0.16, 1.03, 0.32), 0.076, "#FFEB3B")
        m.mirror_x(m.sphere, P(0.16, 1.03, 0.39), 0.036, "#1A0A24")
    # sobrancelhas bravas
    if bravo:
        m.mirror_x(m.box, P(0.16, 1.14, 0.34), (0.12, 0.03, 0.03), "#3E1A10", rot=(0, 0, -25))
    # bochechas (rubor)
    if not bravo and not sombrio:
        m.mirror_x(m.ellipsoid, P(0.27, 0.90, 0.27), (0.05, 0.035, 0.03), "#FF8A80")
    # chifrinhos
    m.mirror_x(m.cone, P(0.17, 1.24, 0.0), 0.07, 0.22, chifre, rot=(-20, 0, -22))
    # orelhinhas/nadadeiras laterais
    m.mirror_x(m.ellipsoid, P(0.34, 1.0, 0.02), (0.03, 0.10, 0.07), asa, rot=(0, 0, -20))


def _skin_classico(m):
    m = _Lite(m)
    _base(m, "#5CC96B", "#F2E6A8", "#2E9E55", "#FFF3C4")


def _skin_fogo(m):
    m = _Lite(m)
    _base(m, "#E5412D", "#FFC46B", "#B3261E", "#FFE082", bravo=True, esp="#FF8F00")
    # chama saindo da ponta da cauda
    t = (0.52, 0.12, -0.04)
    m.cone((t[0], t[1] + 0.04, t[2]), 0.11, 0.32, "#FF6D00", rot=(0, 0, 0), roughness=0.4)
    m.cone((t[0] + 0.0, t[1] + 0.05, t[2]), 0.065, 0.40, "#FFD600", rot=(0, 0, 0), roughness=0.4)
    m.cone((t[0] + 0.07, t[1] + 0.05, t[2]), 0.04, 0.17, "#FF9100", rot=(0, 0, -15))
    # fumacinha nas narinas
    m.mirror_x(m.sphere, (0.05, 0.90, 0.47), 0.02, "#9E9E9E")


def _skin_gelo(m):
    m = _Lite(m)
    _base(m, "#8FD3F4", "#EAF8FF", "#4FA8D8", "#FFFFFF")
    cristal = "#C8F2FF"
    # cristais nas costas e na cabeça
    m.cone((0.0, 1.27, 0.0), 0.06, 0.18, cristal, roughness=0.15, metallic=0.2)
    m.cone((-0.09, 1.27, -0.08), 0.04, 0.12, "#A5E3FF", rot=(-15, 0, 22), roughness=0.15)
    m.cone((0.09, 1.27, -0.08), 0.04, 0.12, "#A5E3FF", rot=(-15, 0, -22), roughness=0.15)
    m.mirror_x(m.cone, (0.22, 0.62, -0.22), 0.06, 0.20, cristal, rot=(-30, 0, -35), roughness=0.15, metallic=0.2)
    # cristal na ponta da cauda
    m.cone((0.52, 0.16, -0.10), 0.07, 0.22, cristal, rot=(0, 0, 0), roughness=0.15, metallic=0.2)
    # floquinhos de neve flutuando perto do chão (apoiados no pé)
    m.mirror_x(m.sphere, (0.33, 0.04, 0.34), 0.04, "#FFFFFF")


def _skin_tesouro(m):
    m = _Lite(m)
    dy = 0.24
    ouro = "#F2B705"
    # monte de moedas
    m.ellipsoid((0, 0.07, 0), (0.55, 0.18, 0.50), "#C99700", metallic=0.6, roughness=0.35)
    m.ellipsoid((0, 0.15, 0), (0.42, 0.16, 0.38), ouro, metallic=0.6, roughness=0.35)
    for i, ang in enumerate(range(0, 360, 36)):
        a = math.radians(ang)
        r = 0.44 if i % 2 else 0.36
        x, z = r * math.sin(a), r * math.cos(a)
        m.cylinder((x, 0.2 if i % 2 else 0.27, z), 0.09, 0.03, "#FFD54F" if i % 2 else "#FFC107",
                   rot=(65 + 10 * (i % 3), ang, 0), metallic=0.6, roughness=0.3)
    m.cylinder((0.0, 0.24, 0.42), 0.1, 0.03, "#FFE082", rot=(70, 0, 0), metallic=0.6, roughness=0.3)
    _base(m, "#F5B921", "#FFF1B0", "#D18A00", "#FFFFFF", dy=dy)
    # coroa pequena entre os chifres
    m.cylinder((0, 1.30 + dy - 0.02, 0.06), 0.14, 0.08, "#D32F2F", metallic=0.3)
    m.cylinder((0, 1.27 + dy, 0.06), 0.145, 0.03, "#FFE082", metallic=0.6)
    for k in range(5):
        a = math.radians(72 * k)
        m.cone((0.12 * math.sin(a), 1.34 + dy, 0.06 + 0.12 * math.cos(a)), 0.035, 0.10, "#FFE082", metallic=0.6)
    m.sphere((0, 1.36 + dy, 0.06), 0.03, "#2979FF", roughness=0.2)


def _skin_sombrio(m):
    m = _Lite(m)
    _base(m, "#4A2C6E", "#8E6BB8", "#241236", "#CFC3E0", sombrio=True, esp="#B388FF")
    # asas maiores, tipo morcego
    m.mirror_x(m.ellipsoid, (0.44, 0.72, -0.24), (0.03, 0.22, 0.2), "#241236", rot=(-10, 25, -50))
    m.mirror_x(m.cone, (0.52, 0.80, -0.26), 0.05, 0.16, "#241236", rot=(-15, 0, -60))
    # chifres extras pontudos
    m.mirror_x(m.cone, (0.28, 1.15, -0.02), 0.045, 0.17, "#CFC3E0", rot=(-10, 0, -60))
    # brilho roxo na ponta da cauda
    m.sphere((0.52, 0.22, -0.10), 0.05, "#B388FF", roughness=0.2)


SKINS = [
    {"id": "classico", "nome": "Dragão Verde", "descricao": "Cospe fogo só em quem esquece de anotar o gasto.",
     "personalidade": "fofo", "build": _skin_classico},
    {"id": "fogo", "nome": "Dragão de Fogo", "descricao": "Queima a fatura inteira antes que ela queime você.",
     "personalidade": "bravo", "build": _skin_fogo},
    {"id": "gelo", "nome": "Dragão de Gelo", "descricao": "Mantém a calma e congela gastos supérfluos.",
     "personalidade": "calmo", "build": _skin_gelo},
    {"id": "tesouro", "nome": "Dragão do Tesouro", "descricao": "Guardião do cofre: cada moeda tem dono.",
     "personalidade": "nobre", "build": _skin_tesouro},
    {"id": "sombrio", "nome": "Dragão Sombrio", "descricao": "Vigia suas dívidas na escuridão.",
     "personalidade": "sombrio", "build": _skin_sombrio},
]
