"""Espécie Cachorro: cãozinho sentado chibi com cinco skins."""
import math
import contextlib
import trimesh

_DETALHE = {"alto": False}
_orig_icosphere = trimesh.creation.icosphere


def _ico(subdivisions=3, radius=1.0, **kw):
    # esferas pequenas com menos triângulos; cabeça e corpo (alto) mantêm 3 subdivisões
    return _orig_icosphere(subdivisions=3 if _DETALHE["alto"] else 2, radius=radius, **kw)


@contextlib.contextmanager
def _alto():
    _DETALHE["alto"] = True
    try:
        yield
    finally:
        _DETALHE["alto"] = False


def _leve(fn):
    """Decorador: constrói a skin com esferas de menor resolução."""
    def w(m):
        trimesh.creation.icosphere = _ico
        try:
            fn(m)
        finally:
            trimesh.creation.icosphere = _orig_icosphere
    w.__name__ = fn.__name__
    return w

ESPECIE = {"id": "cachorro", "nome": "Cachorro"}

PRETO = "#212121"
BRANCO = "#FFFFFF"


def _spot(m, centro, radii, d, r, cor=PRETO):
    """Mancha achatada na superfície de um elipsoide (d = direção normalizada aproximada)."""
    n = math.sqrt(sum(x * x for x in d))
    d = [x / n for x in d]
    p = tuple(centro[i] + radii[i] * d[i] * 0.97 for i in range(3))
    m.ellipsoid(p, (r, r, r * 0.45), cor, rot=(0, 0, 0))


def _base(m, corpo, claro, orelha, nariz=PRETO, lingua=True, cauda=None):
    cauda = cauda or corpo
    # corpo sentado
    with _alto():
        m.ellipsoid((0, 0.36, -0.02), (0.30, 0.34, 0.28), corpo)
    m.ellipsoid((0, 0.34, 0.2), (0.17, 0.24, 0.12), claro)            # barriga clara
    # patas traseiras (coxas) e pés
    m.mirror_x(m.ellipsoid, (0.2, 0.16, 0.02), (0.14, 0.14, 0.2), corpo)
    m.mirror_x(m.ellipsoid, (0.17, 0.06, 0.2), (0.1, 0.06, 0.12), claro)
    # patas dianteiras
    m.mirror_x(m.limb, (0.12, 0.42, 0.22), (0.12, 0.08, 0.3), 0.065, corpo)
    m.mirror_x(m.ellipsoid, (0.12, 0.05, 0.32), (0.08, 0.05, 0.09), claro)
    # cauda
    m.limb((0, 0.14, -0.28), (0.0, 0.3, -0.46), 0.05, cauda)
    m.sphere((0, 0.32, -0.47), 0.06, cauda)
    # cabeça
    with _alto():
        m.sphere((0, 0.88, 0.04), 0.31, corpo)
    # focinho
    m.ellipsoid((0, 0.8, 0.31), (0.16, 0.12, 0.13), claro)
    m.ellipsoid((0, 0.85, 0.42), (0.065, 0.045, 0.045), nariz)
    # boca / língua
    if lingua:
        m.ellipsoid((0, 0.7, 0.38), (0.045, 0.018, 0.075), "#FF6F91", rot=(25, 0, 0))
    m.mirror_x(m.sphere, (0.12, 0.95, 0.3), 0.05, BRANCO)
    m.mirror_x(m.sphere, (0.12, 0.95, 0.335), 0.03, PRETO)
    m.mirror_x(m.sphere, (0.125, 0.965, 0.355), 0.01, BRANCO)
    # orelhas caídas
    m.mirror_x(m.ellipsoid, (0.29, 0.86, 0.0), (0.07, 0.17, 0.12), orelha, rot=(0, 0, -12))
    # bochechas
    m.mirror_x(m.sphere, (0.2, 0.8, 0.28), 0.04, "#FFB4B4")


@_leve
def _skin_caramelo(m):
    _base(m, "#D9923E", "#F6DDB0", "#A8662A", cauda="#D9923E")
    # lenço azul
    m.torus((0, 0.62, 0.03), 0.2, 0.045, "#2F6FD0", rot=(0, 0, 0))
    m.rounded_box((0, 0.55, 0.22), (0.14, 0.12, 0.05), "#2F6FD0", rot=(0, 0, 45))
    # mancha branca no peito/testa
    m.ellipsoid((0, 1.06, 0.26), (0.05, 0.1, 0.05), "#F6DDB0", rot=(-25, 0, 0))


@_leve
def _skin_policial(m):
    _base(m, "#8D6E63", "#E8D5C4", "#5D4037")
    # colete azul-marinho com distintivo
    m.ellipsoid((0, 0.4, 0.04), (0.315, 0.2, 0.29), "#1A2B4C")
    m.sphere((0.09, 0.47, 0.3), 0.045, "#FFD54F", metallic=0.6, roughness=0.3)
    # quepe
    m.cylinder((0, 1.2, 0.02), 0.2, 0.12, "#1A2B4C")
    m.cylinder((0, 1.27, 0.02), 0.23, 0.035, "#1A2B4C")
    m.cylinder((0, 1.15, 0.02), 0.205, 0.03, "#FFD54F", metallic=0.5, roughness=0.4)
    m.ellipsoid((0, 1.14, 0.2), (0.14, 0.015, 0.1), "#111111", rot=(-15, 0, 0))   # aba
    m.sphere((0, 1.21, 0.215), 0.032, "#FFD54F", metallic=0.6, roughness=0.3)


@_leve
def _skin_chef(m):
    _base(m, "#C9A27A", "#F5E6D3", "#8D6240")
    # avental
    m.ellipsoid((0, 0.36, 0.2), (0.22, 0.26, 0.1), BRANCO)
    m.box((0, 0.5, 0.17), (0.3, 0.025, 0.02), BRANCO)
    m.sphere((0, 0.3, 0.3), 0.03, "#E53935")
    # chapéu de chef
    m.cylinder((0, 1.2, 0.0), 0.17, 0.12, BRANCO)
    m.sphere((0, 1.34, 0.0), 0.2, BRANCO)
    m.mirror_x(m.sphere, (0.14, 1.28, 0.0), 0.13, BRANCO)
    m.sphere((0, 1.28, 0.12), 0.13, BRANCO)
    m.sphere((0, 1.28, -0.12), 0.13, BRANCO)
    # colher de pau
    m.limb((0.3, 0.2, 0.34), (0.38, 0.5, 0.3), 0.018, "#A1763A")
    m.ellipsoid((0.39, 0.54, 0.3), (0.045, 0.06, 0.02), "#A1763A")


@_leve
def _skin_astronauta(m):
    _base(m, "#E0E0E0", "#FFFFFF", "#9E9E9E", cauda="#E0E0E0")
    # traje
    m.ellipsoid((0, 0.36, 0.0), (0.325, 0.3, 0.3), "#F5F5F5")
    m.rounded_box((0, 0.42, 0.28), (0.14, 0.1, 0.04), "#1976D2")
    m.sphere((-0.04, 0.42, 0.31), 0.018, "#E53935")
    m.sphere((0.04, 0.42, 0.31), 0.018, "#FDD835")
    # mochila
    m.rounded_box((0, 0.45, -0.34), (0.34, 0.4, 0.14), "#B0BEC5")
    m.mirror_x(m.cylinder, (0.08, 0.2, -0.36), 0.045, 0.1, "#FF7043")
    # anel do capacete e capacete de vidro
    m.torus((0, 0.64, 0.04), 0.25, 0.04, "#B0BEC5", rot=(0, 0, 0))
    m.sphere((0, 0.88, 0.04), 0.38, (150, 210, 255, 90), roughness=0.0)
    # antena
    m.limb((0.26, 1.1, 0.04), (0.3, 1.3, 0.04), 0.012, "#B0BEC5")
    m.sphere((0.3, 1.32, 0.04), 0.03, "#E53935")


@_leve
def _skin_dalmata(m):
    _base(m, BRANCO, BRANCO, PRETO, cauda=BRANCO)
    # manchas no corpo
    cc, cr = (0, 0.36, -0.02), (0.30, 0.34, 0.28)
    for d, r in (((0.9, 0.3, 0.2), 0.055), ((-0.8, 0.5, 0.3), 0.06), ((0.5, 0.8, -0.3), 0.05),
                 ((-0.4, 0.4, -0.9), 0.06)):
        _spot(m, cc, cr, d, r)
    hc, hr = (0, 0.88, 0.04), (0.31, 0.31, 0.31)
    for d, r in (((0.5, 0.8, 0.1), 0.06), ((-0.9, 0.3, -0.2), 0.05)):
        _spot(m, hc, hr, d, r)
    # mancha no olho
    m.ellipsoid((-0.13, 0.96, 0.29), (0.085, 0.085, 0.05), PRETO, rot=(0, 0, 0))
    m.sphere((-0.12, 0.96, 0.325), 0.05, BRANCO)
    m.sphere((-0.12, 0.96, 0.36), 0.03, PRETO)
    # coxa manchada
    # gravata vermelha
    m.ellipsoid((0, 0.6, 0.22), (0.045, 0.045, 0.04), "#C62828")
    m.ellipsoid((0, 0.48, 0.26), (0.05, 0.1, 0.025), "#C62828", rot=(-5, 0, 0))
    # maleta
    m.rounded_box((0.33, 0.08, 0.33), (0.2, 0.15, 0.07), "#5D4037", rot=(0, 20, 0))
    m.box((0.33, 0.165, 0.34), (0.08, 0.02, 0.02), "#FFD54F", rot=(0, 20, 0), metallic=0.6)


SKINS = [
    {"id": "caramelo", "nome": "Vira-lata Caramelo",
     "descricao": "Patrimônio nacional: leal, fofo e sempre de olho no troquinho.",
     "personalidade": "fofo", "build": _skin_caramelo},
    {"id": "policial", "nome": "Cão Fiscal",
     "descricao": "Fiscaliza cada gasto e farejou aquele delivery escondido.",
     "personalidade": "detetive", "build": _skin_policial},
    {"id": "chef", "nome": "Cão Chef",
     "descricao": "Cozinha em casa e economiza com gosto.",
     "personalidade": "alegre", "build": _skin_chef},
    {"id": "astronauta", "nome": "Cão Astronauta",
     "descricao": "Sonha alto: a meta de economia é a Lua.",
     "personalidade": "sonhador", "build": _skin_astronauta},
    {"id": "dalmata", "nome": "Dálmata Investidor",
     "descricao": "Gravata, maleta e juros compostos: nobre até no latido.",
     "personalidade": "nobre", "build": _skin_dalmata},
]
