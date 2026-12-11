"""Espécie Gato: gatinho sentado chibi, orelhas em cone, bigodes e cauda curva."""
import numpy as np
import trimesh
from trimesh.visual.material import PBRMaterial

ESPECIE = {"id": "gato", "nome": "Gato"}


def _baixa_res(m):
    """Troca as primitivas da instância por versões de menos triângulos (limite 15k)."""
    from lib3d import _rgba, _rot_from_euler

    def _add(mesh, color, pos, rot=(0, 0, 0), roughness=0.6, metallic=0.0):
        return m._add(mesh, color, pos, rot, roughness=roughness, metallic=metallic)

    def ellipsoid(pos, radii, color, rot=(0, 0, 0), **kw):
        g = trimesh.creation.icosphere(subdivisions=2, radius=1.0)
        g.apply_scale(radii)
        return _add(g, color, pos, rot, **kw)

    def sphere(pos, r, color, **kw):
        return ellipsoid(pos, (r, r, r), color, **kw)

    def limb(a, b, r, color, **kw):
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        n = float(np.linalg.norm(d))
        g = trimesh.creation.capsule(height=max(n, 1e-4), radius=r, count=[6, 8])
        g.apply_transform(trimesh.geometry.align_vectors([0, 0, 1], d / n))
        g.apply_translation((a + b) / 2)
        g.visual = trimesh.visual.TextureVisuals(material=PBRMaterial(
            baseColorFactor=_rgba(color), roughnessFactor=kw.get("roughness", 0.6),
            metallicFactor=kw.get("metallic", 0.0)))
        m.parts.append(g)
        return g

    def cone(pos, r, h, color, rot=(0, 0, 0), **kw):
        g = trimesh.creation.cone(radius=r, height=h, sections=12)
        g.apply_transform(_rot_from_euler(-90, 0, 0))
        return _add(g, color, pos, rot, **kw)

    def cylinder(pos, r, h, color, rot=(0, 0, 0), **kw):
        g = trimesh.creation.cylinder(radius=r, height=h, sections=16)
        g.apply_transform(_rot_from_euler(-90, 0, 0))
        return _add(g, color, pos, rot, **kw)

    def torus(pos, major, minor, color, rot=(0, 0, 0), **kw):
        g = trimesh.creation.torus(major_radius=major, minor_radius=minor, major_sections=24, minor_sections=6)
        g.apply_transform(_rot_from_euler(-90, 0, 0))
        return _add(g, color, pos, rot, **kw)

    for f in (ellipsoid, sphere, limb, cone, cylinder, torus):
        setattr(m, f.__name__, f)

PRETO = "#212121"
BRANCO = "#FFFFFF"
OURO = "#FFC107"
VERMELHO = "#D32F2F"


def _cauda(m, cor, ponta=None, lado=1):
    """Cauda curva atrás do corpo, subindo em S."""
    pts = [(0.16 * lado, 0.12, -0.2), (0.3 * lado, 0.1, -0.3), (0.42 * lado, 0.2, -0.28),
           (0.46 * lado, 0.36, -0.2), (0.4 * lado, 0.5, -0.14)]
    for a, b in zip(pts, pts[1:]):
        m.limb(a, b, 0.06, cor)
    m.sphere(pts[-1], 0.06, ponta or cor)
    for p in pts[1:-1]:
        m.sphere(p, 0.06, cor)


def _base(m, pelo, barriga, nariz="#F48FB1", orelha_int="#F8BBD0", listras=None, olhos="#212121", pata_acenando=False):
    _baixa_res(m)
    # corpo sentado e patas traseiras
    m.ellipsoid((0, 0.3, -0.02), (0.29, 0.3, 0.26), pelo)
    m.ellipsoid((0, 0.28, 0.14), (0.17, 0.2, 0.14), barriga)
    m.mirror_x(m.ellipsoid, (0.22, 0.13, 0.03), (0.13, 0.13, 0.2), pelo)
    # patas dianteiras
    m.mirror_x(m.limb, (0.1, 0.3, 0.2), (0.1, 0.07, 0.27), 0.065, pelo)
    m.mirror_x(m.ellipsoid, (0.1, 0.05, 0.3), (0.075, 0.05, 0.09), barriga)
    _cauda(m, pelo, listras if listras else None)
    # cabeça larga (chibi)
    m.ellipsoid((0, 0.72, 0.04), (0.34, 0.28, 0.29), pelo)
    # bochechas
    m.mirror_x(m.sphere, (0.2, 0.64, 0.17), 0.1, pelo)
    m.ellipsoid((0, 0.6, 0.27), (0.11, 0.07, 0.05), barriga)  # focinho
    # orelhas (cones) com interior
    m.mirror_x(m.cone, (0.19, 0.89, 0.02), 0.12, 0.2, pelo, rot=(0, 0, -18))
    m.mirror_x(m.cone, (0.19, 0.89, 0.06), 0.07, 0.15, orelha_int, rot=(0, 0, -18))
    # olhos grandes e brilho
    m.mirror_x(m.ellipsoid, (0.13, 0.72, 0.305), (0.055, 0.07, 0.04), olhos)
    m.mirror_x(m.sphere, (0.145, 0.74, 0.345), 0.016, BRANCO)
    # nariz e boquinha
    m.ellipsoid((0, 0.64, 0.335), (0.035, 0.025, 0.02), nariz)
    m.mirror_x(m.limb, (0.0, 0.615, 0.335), (0.03, 0.595, 0.33), 0.006, PRETO)
    # bigodes
    m.mirror_x(m.limb, (0.14, 0.63, 0.29), (0.38, 0.67, 0.25), 0.005, BRANCO)
    m.mirror_x(m.limb, (0.14, 0.61, 0.29), (0.38, 0.6, 0.25), 0.005, BRANCO)
    m.mirror_x(m.limb, (0.14, 0.59, 0.28), (0.36, 0.53, 0.24), 0.005, BRANCO)
    if listras:
        for dx in (-0.1, 0.0, 0.1):
            m.limb((dx, 0.97, 0.12), (dx * 1.1, 0.93, 0.2), 0.016, listras)


def _skin_classico(m):
    _base(m, "#FF9800", "#FFE0B2", listras="#E65100")
    # corpo listrado
    m.mirror_x(m.limb, (0.27, 0.35, 0.05), (0.26, 0.2, 0.14), 0.02, "#E65100")
    m.mirror_x(m.limb, (0.28, 0.3, -0.05), (0.27, 0.15, 0.02), 0.02, "#E65100")
    # olhinhos sonolentos: pálpebras
    m.mirror_x(m.ellipsoid, (0.13, 0.76, 0.32), (0.064, 0.035, 0.04), "#FF9800")
    # almofadinha de preguiça sob o gato
    m.ellipsoid((0, 0.02, 0.0), (0.4, 0.03, 0.34), "#FFCC80")


def _skin_ninja(m):
    _base(m, "#2B2B33", "#4A4A55", nariz="#F48FB1", orelha_int="#B71C1C", olhos="#FFEB3B")
    # máscara cobrindo parte inferior do rosto
    m.ellipsoid((0, 0.55, 0.12), (0.3, 0.1, 0.27), "#1B1B22")
    m.ellipsoid((0, 0.6, 0.28), (0.12, 0.07, 0.06), "#1B1B22")
    # pupilas finas
    m.mirror_x(m.ellipsoid, (0.13, 0.72, 0.345), (0.012, 0.055, 0.01), PRETO)
    # faixa vermelha na cabeça e nó com pontas
    m.ellipsoid((0, 0.83, 0.04), (0.325, 0.04, 0.285), VERMELHO)
    m.sphere((0, 0.82, -0.25), 0.05, VERMELHO)
    m.limb((0, 0.82, -0.25), (0.14, 0.7, -0.38), 0.035, VERMELHO)
    m.limb((0, 0.82, -0.25), (-0.1, 0.66, -0.4), 0.035, VERMELHO)
    # cinto vermelho
    m.ellipsoid((0, 0.3, -0.02), (0.295, 0.028, 0.265), VERMELHO)


def _skin_mago(m):
    _base(m, "#9E9E9E", "#E0E0E0", listras="#616161")
    AZUL, ESTRELA = "#283593", "#FFEB3B"
    # chapéu de mago: aba, cone e ponta tombada
    m.cylinder((0, 0.9, 0.04), 0.3, 0.035, AZUL)
    m.cone((0, 0.9, 0.04), 0.22, 0.4, AZUL, rot=(0, 0, 0))
    m.limb((0, 1.28, 0.04), (0.07, 1.36, 0.06), 0.03, AZUL)
    m.torus((0, 0.93, 0.04), 0.2, 0.02, ESTRELA)
    # estrelas no chapéu
    m.sphere((0.0, 1.0, 0.2), 0.035, ESTRELA)
    m.sphere((0.09, 1.1, 0.12), 0.03, ESTRELA)
    m.sphere((-0.1, 1.05, 0.14), 0.03, ESTRELA)
    # cajado com orbe na pata direita
    m.limb((-0.36, 0.02, 0.32), (-0.36, 0.9, 0.3), 0.025, "#6D4C41")
    m.sphere((-0.36, 0.97, 0.3), 0.07, "#4FC3F7", metallic=0.1, roughness=0.2)
    m.torus((-0.36, 0.9, 0.3), 0.05, 0.012, OURO)
    m.limb((-0.1, 0.25, 0.22), (-0.34, 0.38, 0.3), 0.055, "#9E9E9E")
    # manto
    m.ellipsoid((0, 0.25, -0.1), (0.31, 0.26, 0.2), AZUL)


def _skin_sorte(m):
    _base(m, BRANCO, "#FFF8E1", orelha_int="#FFCDD2")
    # pata direita levantada acenando (no lado do gato +X visto de frente fica à esquerda)
    m.limb((0.17, 0.4, 0.2), (0.3, 0.62, 0.3), 0.065, BRANCO)
    m.sphere((0.31, 0.66, 0.31), 0.08, BRANCO)
    m.sphere((0.33, 0.68, 0.38), 0.03, "#F8BBD0")
    # coleira vermelha com sininho
    m.ellipsoid((0, 0.53, 0.05), (0.27, 0.04, 0.24), VERMELHO)
    m.sphere((0, 0.5, 0.29), 0.045, OURO, metallic=0.5, roughness=0.3)
    m.sphere((0, 0.48, 0.34), 0.012, "#795548")
    # moeda dourada na pata esquerda
    m.cylinder((-0.14, 0.22, 0.4), 0.09, 0.025, OURO, rot=(90, 0, 0), metallic=0.6, roughness=0.3)
    m.cylinder((-0.14, 0.22, 0.4), 0.06, 0.03, "#FFE082", rot=(90, 0, 0), metallic=0.6, roughness=0.3)
    # manchinha de sorte
    m.ellipsoid((-0.15, 0.85, 0.2), (0.07, 0.05, 0.05), "#FFB74D")


def _skin_pirata(m):
    _base(m, "#6D4C41", "#D7CCC8", listras="#3E2723")
    # lenço vermelho na cabeça
    m.ellipsoid((0, 0.86, 0.03), (0.31, 0.14, 0.27), VERMELHO)
    m.sphere((0.08, 0.82, 0.26), 0.014, BRANCO)
    m.sphere((-0.1, 0.9, 0.2), 0.014, BRANCO)
    m.sphere((0.2, 0.9, 0.08), 0.014, BRANCO)
    m.limb((0.0, 0.82, -0.24), (-0.18, 0.7, -0.34), 0.04, VERMELHO)
    m.limb((0.0, 0.82, -0.24), (0.05, 0.66, -0.36), 0.04, VERMELHO)
    # orelhas ainda aparecem por cima
    # tapa-olho (olho +X) com tira
    m.ellipsoid((0.13, 0.72, 0.325), (0.095, 0.1, 0.05), "#1B1B1B")
    m.limb((0.13, 0.8, 0.33), (-0.06, 0.87, 0.3), 0.014, PRETO)
    m.limb((-0.06, 0.87, 0.3), (-0.26, 0.82, 0.18), 0.014, PRETO)
    m.limb((0.2, 0.7, 0.3), (0.31, 0.7, 0.2), 0.014, PRETO)
    # brinco dourado na orelha esquerda do gato
    m.torus((-0.3, 0.6, 0.06), 0.045, 0.012, OURO, rot=(0, 90, 0), metallic=0.6, roughness=0.3)
    # cicatriz fofa e pata de gancho dourado
    m.limb((-0.12, 0.64, 0.3), (-0.2, 0.7, 0.27), 0.007, "#EFEBE9")
    m.limb((-0.1, 0.1, 0.3), (-0.1, 0.1, 0.36), 0.03, "#BDBDBD", metallic=0.7)


SKINS = [
    {"id": "classico", "nome": "Gato Laranja",
     "descricao": "Cochila em cima do cofrinho e só acorda pra economizar.",
     "personalidade": "fofo", "build": _skin_classico},
    {"id": "ninja", "nome": "Gato Ninja",
     "descricao": "Some com os gastos supérfluos sem fazer barulho.",
     "personalidade": "furtivo", "build": _skin_ninja},
    {"id": "mago", "nome": "Gato Mago",
     "descricao": "Transforma sobras do mês em investimento, num passe de mágica.",
     "personalidade": "sábio", "build": _skin_mago},
    {"id": "sorte", "nome": "Gato da Sorte",
     "descricao": "Acena pra cada moeda que entra na conta.",
     "personalidade": "sortudo", "build": _skin_sorte},
    {"id": "pirata", "nome": "Gato Pirata",
     "descricao": "Caça tesouros e promoções pelos sete mares do mercado.",
     "personalidade": "pirata", "build": _skin_pirata},
]
