"""Slime de RPG: gota/pudim achatado com bico no topo, olhos grandes e brilho de gelatina."""

ESPECIE = {"id": "slime", "nome": "Slime"}

import trimesh


def _peq(m, pos, radii, color, rot=(0, 0, 0), **kw):
    """Elipsoide de baixa resolução (320 tri) para detalhes pequenos."""
    g = trimesh.creation.icosphere(subdivisions=2, radius=1.0)
    if not hasattr(radii, "__len__"):
        radii = (radii, radii, radii)
    g.apply_scale(radii)
    return m._add(g, color, pos, rot, **kw)


def _peq2(m, pos, radii, color, **kw):
    """Versão espelhada em X de _peq."""
    _peq(m, pos, radii, color, **kw)
    _peq(m, (-pos[0], pos[1], pos[2]), radii, color, **kw)


R = 0.2  # roughness baixa = gelatina


def _base(m, cor, escala=1.0, metal=0.0, rough=R, olhos="#FFFFFF", pupila="#212121", boca="#37474F",
          brilho="#FFFFFF", rosto=True, bochechas="#FF8A80"):
    s = escala
    # corpo em forma de pudim achatado
    m.ellipsoid((0, 0.34 * s, 0), (0.50 * s, 0.34 * s, 0.45 * s), cor, roughness=rough, metallic=metal)
    # base levemente mais larga (efeito derretido)
    m.ellipsoid((0, 0.07 * s, 0), (0.54 * s, 0.10 * s, 0.49 * s), cor, roughness=rough, metallic=metal)
    # bico no topo (gotinha)
    m.cone((0, 0.58 * s, 0), 0.15 * s, 0.26 * s, cor, roughness=rough, metallic=metal)
    _peq(m, (0, 0.84 * s, 0), 0.025 * s, cor, roughness=rough, metallic=metal)
    # brilho
    _peq(m, (-0.24 * s, 0.52 * s, 0.26 * s), 0.05 * s, brilho, roughness=0.1)
    _peq(m, (-0.15 * s, 0.58 * s, 0.30 * s), 0.025 * s, brilho, roughness=0.1)
    if rosto:
        _peq2(m, (0.16 * s, 0.38 * s, 0.365 * s), 0.085 * s, olhos, roughness=0.3)
        _peq2(m, (0.16 * s, 0.375 * s, 0.43 * s), 0.05 * s, pupila, roughness=0.3)
        _peq2(m, (0.18 * s, 0.395 * s, 0.468 * s), 0.016 * s, "#FFFFFF", roughness=0.1)
        # boquinha
        _peq(m, (0, 0.27 * s, 0.445 * s), (0.065 * s, 0.032 * s, 0.04 * s), boca)
        if bochechas:
            _peq2(m, (0.27 * s, 0.28 * s, 0.37 * s), (0.065 * s, 0.04 * s, 0.045 * s), bochechas)


def _skin_classico(m):
    _base(m, "#66D36E")


def _skin_azul(m):
    _base(m, "#4FA3F7", bochechas="#F8BBD0")
    # tímido: olhinhos olhando de lado, mais para baixo e gotinha de suor
    _peq(m, (0.36, 0.55, 0.22), 0.03, "#B3E5FC", roughness=0.1)
    _peq(m, (0.36, 0.50, 0.22), (0.022, 0.04, 0.022), "#B3E5FC", roughness=0.1)
    # franjinha de gelatina escura cobrindo parte do rosto
    m.ellipsoid((0.0, 0.62, 0.20), (0.22, 0.05, 0.12), "#2F7FD1", roughness=0.2)


def _skin_rei(m):
    _base(m, "#9C6BEA", escala=1.25, bochechas="#F48FB1")
    s = 1.25
    # coroa dourada
    ouro = dict(roughness=0.25, metallic=0.8)
    m.cylinder((0, 0.86 * s, 0), 0.13 * s, 0.07 * s, "#FFC107", **ouro)
    for i, (x, z) in enumerate([(0.11, 0), (-0.11, 0), (0, 0.11), (0, -0.11)]):
        m.cone((x * s, 0.895 * s, z * s), 0.045 * s, 0.11 * s, "#FFC107", **ouro)
        _peq(m, (x * s, 1.01 * s, z * s), 0.022 * s, "#E53935", roughness=0.2)
    _peq(m, (0, 0.86 * s, 0.13 * s), 0.025 * s, "#E53935", roughness=0.2)
    # bigodinho real / barba de gelatina branca
    _peq2(m, (0.05 * s, 0.31 * s, 0.43 * s), (0.05 * s, 0.018 * s, 0.02 * s), "#FFFFFF")
    # manto vermelho nas costas
    m.ellipsoid((0, 0.28 * s, -0.36 * s), (0.42 * s, 0.30 * s, 0.07 * s), "#C62828", roughness=0.5)


def _skin_metal(m):
    _base(m, "#C9D1D9", metal=0.9, rough=0.25, olhos="#E3F2FD", pupila="#0D1B2A", boca="#263238", bochechas=None)
    # sobrancelhas convencidas e sorrisinho torto
    m.mirror_x(m.box, (0.16, 0.50, 0.40), (0.14, 0.03, 0.03), "#263238", rot=(0, 0, 18))
    _peq(m, (0.03, 0.27, 0.435), (0.07, 0.02, 0.025), "#263238", rot=(0, 0, -10))
    # faixas de velocidade coladas atrás do corpo
    for y, c in [(0.20, 0.34), (0.32, 0.40), (0.44, 0.30)]:
        m.limb((0, y, -0.30), (0, y, -0.30 - c), 0.035, "#90A4AE", roughness=0.3, metallic=0.9)
    # brilho estrelinha
    _peq(m, (0.28, 0.62, 0.22), 0.025, "#FFFFFF", roughness=0.1)


def _skin_moedas(m):
    _base(m, "#FFD54F", metal=0.35, rough=0.2, bochechas="#FF8A65")
    ouro = dict(roughness=0.25, metallic=0.9)
    # fenda de cofre no topo, com moeda entrando
    m.box((0, 0.655, 0.16), (0.22, 0.03, 0.05), "#5D4037", rot=(25, 0, 0))
    m.cylinder((0, 0.74, 0.17), 0.09, 0.025, "#FFB300", rot=(90, 0, 0), **ouro)
    # moedas espetadas na gelatina, viradas para fora
    for pos, ry in [((0.40, 0.20, 0.24), 55), ((-0.40, 0.20, 0.24), -55),
                    ((0.46, 0.38, -0.10), 100), ((-0.46, 0.36, -0.10), -100),
                    ((0.0, 0.30, -0.46), 180)]:
        m.cylinder(pos, 0.09, 0.025, "#FFB300", rot=(90, ry, 0), **ouro)


SKINS = [
    {"id": "classico", "nome": "Slime Verde",
     "descricao": "Fofo e molenga: gruda em cada centavo que você economiza.",
     "personalidade": "fofo", "build": _skin_classico},
    {"id": "azul", "nome": "Slime Azul",
     "descricao": "Tímido, mas fica vermelho (azul?) toda vez que a fatura chega.",
     "personalidade": "timido", "build": _skin_azul},
    {"id": "rei", "nome": "Rei Slime",
     "descricao": "Reina sobre o orçamento e decreta: sem gasto supérfluo neste reino!",
     "personalidade": "nobre", "build": _skin_rei},
    {"id": "metal", "nome": "Slime de Metal",
     "descricao": "Raro e veloz: some com a sua grana antes de você piscar... ou será que ele investe?",
     "personalidade": "convencido", "build": _skin_metal},
    {"id": "moedas", "nome": "Slime Cofrinho",
     "descricao": "Poupador nato: engole moedinhas e só devolve com juros.",
     "personalidade": "poupador", "build": _skin_moedas},
]
