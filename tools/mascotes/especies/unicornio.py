"""Unicórnio filhote sentado, estilo chibi/toy."""
import math

ESPECIE = {"id": "unicornio", "nome": "Unicórnio"}

import trimesh as _tm
from lib3d import _rot_from_euler as _rot


def _leve(m):
    """Esferas pequenas com menos subdivisões (poucos triângulos); grandes mantêm 3."""
    def ellipsoid(pos, radii, color, rot=(0, 0, 0), **kw):
        sub = 3 if max(radii) >= 0.3 else (2 if max(radii) >= 0.065 else 1)
        mesh = _tm.creation.icosphere(subdivisions=sub, radius=1.0)
        mesh.apply_scale(radii)
        return m._add(mesh, color, pos, rot, **kw)

    def sphere(pos, r, color, **kw):
        return ellipsoid(pos, (r, r, r), color, **kw)
    def torus(pos, major, minor, color, rot=(0, 0, 0), **kw):
        mesh = _tm.creation.torus(major_radius=major, minor_radius=minor, major_sections=16, minor_sections=6)
        mesh.apply_transform(_rot(-90, 0, 0))
        return m._add(mesh, color, pos, rot, **kw)
    m.ellipsoid = ellipsoid
    m.sphere = sphere
    m.torus = torus



def _horn(m, base, comprimento, r, cor, aneis, tilt=14, sections=16, metallic=0.0, rough=0.4):
    """Chifre em espiral: cone + anéis (toros) empilhados ao longo do eixo inclinado."""
    t = math.radians(tilt)
    d = (0.0, math.cos(t), math.sin(t))
    m.cone(base, r, comprimento, cor, rot=(tilt, 0, 0), sections=sections, metallic=metallic, roughness=rough)
    n = 5
    for i in range(n):
        f = (i + 0.7) / (n + 0.3)
        p = (base[0] + d[0] * comprimento * f, base[1] + d[1] * comprimento * f, base[2] + d[2] * comprimento * f)
        rr = r * (1 - f) * 1.02
        m.torus(p, rr, 0.022, aneis[i % len(aneis)], rot=(tilt, 0, 0), metallic=metallic, roughness=rough)


def _base(m, corpo, focinho, crina, chifre, aneis, casco, olho="#3E2A5C", rosa="#FFB3C7",
          metal=0.0, rough=0.6, orelha_int=None):
    _leve(m)
    k = dict(metallic=metal, roughness=rough)
    # cauda (esferas coloridas, atrás)
    cauda = [((0, 0.30, -0.36), 0.12), ((0.05, 0.36, -0.46), 0.11), ((-0.04, 0.46, -0.50), 0.10),
             ((0.03, 0.57, -0.50), 0.09)]
    for i, (p, r) in enumerate(cauda):
        m.sphere(p, r, crina[i % len(crina)], **k)
    # corpo
    m.ellipsoid((0, 0.36, -0.02), (0.32, 0.33, 0.30), corpo, **k)
    m.ellipsoid((0, 0.34, 0.20), (0.2, 0.2, 0.12), focinho if False else corpo, **k)
    # patas traseiras (coxas) e cascos à frente
    m.mirror_x(m.ellipsoid, (0.25, 0.17, -0.04), (0.13, 0.16, 0.2), corpo, **k)
    m.mirror_x(m.ellipsoid, (0.24, 0.045, 0.2), (0.075, 0.05, 0.085), casco, **k)
    # patas dianteiras
    m.mirror_x(m.limb, (0.13, 0.30, 0.2), (0.13, 0.06, 0.27), 0.075, corpo, **k)
    m.mirror_x(m.ellipsoid, (0.13, 0.05, 0.28), (0.08, 0.055, 0.09), casco, **k)
    # cabeça
    m.sphere((0, 0.84, 0.06), 0.31, corpo, **k)
    # focinho arredondado
    m.ellipsoid((0, 0.74, 0.31), (0.15, 0.115, 0.115), focinho, **k)
    m.mirror_x(m.sphere, (0.05, 0.75, 0.415), 0.018, "#6B4A5E")  # narinas
    # bochechas
    m.mirror_x(m.ellipsoid, (0.2, 0.74, 0.27), (0.06, 0.04, 0.03), rosa, **k)
    # olhos grandes
    m.mirror_x(m.sphere, (0.125, 0.87, 0.33), 0.075, "#FFFFFF")
    m.mirror_x(m.sphere, (0.125, 0.865, 0.385), 0.048, olho)
    m.mirror_x(m.sphere, (0.135, 0.88, 0.425), 0.017, "#FFFFFF")
    # orelhas
    m.mirror_x(m.cone, (0.19, 1.02, -0.02), 0.09, 0.26, corpo, rot=(-5, 0, -22), sections=16, **k)
    m.mirror_x(m.cone, (0.19, 1.04, 0.01), 0.05, 0.16, orelha_int or rosa, rot=(-5, 0, -22), sections=16)
    # chifre
    _horn(m, (0, 1.09, 0.19), 0.44, 0.095, chifre, aneis, metallic=0.0)
    # crina: franja do lado + nuca + pescoço
    m.mirror_x(m.sphere, (0.12, 1.07, 0.2), 0.1, crina[0], **k)
    m.sphere((0, 1.1, 0.04), 0.1, crina[4 % len(crina)], **k)
    m.sphere((0, 1.06, -0.02), 0.11, crina[1 % len(crina)], **k)
    m.mirror_x(m.sphere, (0.19, 1.0, 0.0), 0.075, crina[2 % len(crina)], **k)
    m.sphere((0, 0.98, -0.2), 0.1, crina[2 % len(crina)], **k)
    m.sphere((0, 0.82, -0.3), 0.1, crina[3 % len(crina)], **k)
    m.sphere((0, 0.62, -0.34), 0.09, crina[4 % len(crina)], **k)


def _estrela(m, pos, r, cor, **kw):
    """Estrelinha: duas esferas achatadas em cruz + centro."""
    m.ellipsoid(pos, (r, r * 0.3, r * 0.3), cor, rot=(0, 0, 0), **kw)
    m.ellipsoid(pos, (r * 0.3, r, r * 0.3), cor, **kw)
    m.sphere(pos, r * 0.38, cor, **kw)


def _skin_classico(m):
    arco = ["#FF6B9A", "#FFB74D", "#FFEE58", "#66D9A0", "#64B5F6"]
    _base(m, "#FFFFFF", "#FFE9F0", arco, "#FFF3C4", ["#FFB74D", "#FF8FB1", "#B388FF"], "#D7B8F0")
    # florzinha
    for i in range(5):
        a = i * 2 * math.pi / 5
        m.sphere((0.17 + 0.03 * math.cos(a) - 0.0, 1.0 + 0.03 * math.sin(a), 0.2), 0.016, "#FF8FB1")
    m.sphere((0.17, 1.0, 0.205), 0.016, "#FFEE58")
    # estrelinha no flanco
    _estrela(m, (0.30, 0.42, 0.1), 0.04, "#FFD54F")


def _skin_sombrio(m):
    roxo = ["#7E3FBF", "#4A2478", "#9C4DD8", "#5B2C94", "#B07CF0"]
    _base(m, "#3B3250", "#4D4266", roxo, "#CFD8E0", ["#E8EEF3", "#9FB0BF"], "#15121B",
          olho="#C13CFF", rosa="#5A3A7A", orelha_int="#7E3FBF", metal=0.0)
    # olhos brilhantes: pupilas roxas ja no base; sobrancelhas serias
    m.mirror_x(m.box, (0.12, 0.96, 0.37), (0.1, 0.022, 0.03), "#15121B", rot=(0, 0, -18))
    # pequenas asas de morcego
    for s in (1, -1):
        m.ellipsoid((0.33 * s, 0.5, -0.14), (0.04, 0.13, 0.2), "#4A2478", rot=(0, 0, -25 * s))
        m.cone((0.4 * s, 0.6, -0.14), 0.035, 0.17, "#4A2478", rot=(0, 0, -60 * s), sections=12)
        m.cone((0.4 * s, 0.5, -0.3), 0.03, 0.14, "#4A2478", rot=(-40, 0, -60 * s), sections=12)
    # lua minguante no peito
    m.torus((0, 0.5, 0.28), 0.05, 0.014, "#CFD8E0", rot=(90, 0, 0))


def _skin_princesa(m):
    rosa = ["#FF7FB0", "#FFC1D9", "#FF9EC6", "#FFD6E7", "#FF7FB0"]
    _base(m, "#FFD3E4", "#FFF0F6", rosa, "#FFE082", ["#FFC107", "#FFE082"], "#F3A3C3",
          olho="#7A3F8F", rosa="#FF8FB8", metal=0.0)
    ouro = dict(metallic=0.6, roughness=0.3)
    # tiara
    m.torus((0, 1.12, 0.03), 0.17, 0.02, "#FFC107", rot=(8, 0, 0), **ouro)
    m.mirror_x(m.cone, (0.1, 1.13, 0.1), 0.025, 0.09, "#FFC107", sections=12, **ouro)
    m.mirror_x(m.sphere, (0.1, 1.23, 0.1), 0.022, "#FF5C93")
    m.sphere((0, 1.14, 0.17), 0.03, "#7FD8FF")
    # laço no pescoço
    m.mirror_x(m.ellipsoid, (0.1, 0.62, 0.28), (0.09, 0.07, 0.04), "#E91E63", rot=(0, 0, 20))
    m.sphere((0, 0.62, 0.3), 0.04, "#C2185B")
    # colar de pérolas
    m.sphere((0, 0.5, 0.3), 0.025, "#FFFFFF")
    # laço na cauda
    m.mirror_x(m.ellipsoid, (0.07, 0.62, -0.5), (0.07, 0.05, 0.03), "#E91E63", rot=(0, 0, 20))
    m.sphere((0, 0.62, -0.5), 0.03, "#C2185B")


def _skin_cosmico(m):
    cor = ["#7C4DFF", "#26C6DA", "#B388FF", "#4DD0E1", "#7C4DFF"]
    _base(m, "#2B3AA0", "#3F51B5", cor, "#E1BEE7", ["#26C6DA", "#B388FF", "#FFEE58"], "#0D1257",
          olho="#80DEEA", rosa="#5C6BC0", orelha_int="#7C4DFF")
    amar = "#FFEE58"
    _estrela(m, (0.28, 0.5, 0.15), 0.08, amar)
    _estrela(m, (-0.3, 0.34, 0.1), 0.07, amar)
    _estrela(m, (0.26, 0.2, -0.2), 0.06, amar)
    _estrela(m, (0.0, 0.5, 0.31), 0.06, amar)
    m.sphere((0.2, 1.0, 0.27), 0.015, amar)
    m.sphere((-0.15, 0.62, 0.25), 0.015, amar)
    # anel/planeta pequeno flutuando perto da cauda? mantém simples: pontinhos
    m.sphere((0.05, 0.35, 0.3), 0.015, amar)


def _skin_dourado(m):
    ouro = ["#FFC107", "#FFD54F", "#FFB300", "#FFE082", "#FFC107"]
    _base(m, "#FFD54F", "#FFE8A3", ouro, "#B2EBF2", ["#E0F7FA", "#80DEEA"], "#E09B00",
          olho="#5D3A00", rosa="#FFB74D", metal=0.7, rough=0.28, orelha_int="#FFB300")
    # chifre de cristal facetado por cima do cone comum
    m.cone((0, 1.09, 0.19), 0.07, 0.5, "#B2EBF2", rot=(14, 0, 0), sections=6, metallic=0.1, roughness=0.1)
    # coroinha
    m.torus((0, 1.12, 0.03), 0.16, 0.018, "#FF8F00", rot=(8, 0, 0), metallic=0.8, roughness=0.25)
    m.mirror_x(m.sphere, (0.1, 1.13, 0.12), 0.026, "#E53935")
    m.sphere((0, 1.13, 0.17), 0.026, "#43A047")
    # medalhão/moeda no peito
    m.cylinder((0, 0.48, 0.3), 0.07, 0.025, "#FFF176", rot=(90, 0, 0), metallic=0.9, roughness=0.2)
    m.cylinder((0, 0.48, 0.31), 0.045, 0.02, "#FF8F00", rot=(90, 0, 0), metallic=0.9, roughness=0.25)
    # moedinhas na cauda
    m.cylinder((0.1, 0.25, -0.5), 0.045, 0.02, "#FFF176", rot=(0, 0, 90), metallic=0.9, roughness=0.2)


SKINS = [
    {"id": "classico", "nome": "Unicórnio Arco-íris",
     "descricao": "Cada centavo poupado vira um arco-íris.", "personalidade": "fofo", "build": _skin_classico},
    {"id": "sombrio", "nome": "Unicórnio Sombrio",
     "descricao": "Assombra as suas compras por impulso.", "personalidade": "sombrio", "build": _skin_sombrio},
    {"id": "princesa", "nome": "Unicórnio Princesa",
     "descricao": "Realeza que sabe o preço de cada joia.", "personalidade": "nobre", "build": _skin_princesa},
    {"id": "cosmico", "nome": "Unicórnio Cósmico",
     "descricao": "Sonha com uma reserva de emergência estelar.", "personalidade": "sonhador", "build": _skin_cosmico},
    {"id": "dourado", "nome": "Unicórnio de Ouro",
     "descricao": "Raro, rico e investindo em cristais.", "personalidade": "rico", "build": _skin_dourado},
]
