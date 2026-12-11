"""Espécie Pato: clássico, detetive, psicopato, jason, pirata e ricaço."""
import numpy as np
import trimesh
from lib3d import _rot_from_euler

ESPECIE = {"id": "pato", "nome": "Pato"}

AMARELO = "#FFD93B"
LARANJA = "#FF8F00"
PRETO = "#212121"


# ---------- helpers locais (low-poly) ----------
def E(m, pos, radii, color, sub=2, rot=(0, 0, 0), **kw):
    """Elipsoide com subdivisão configurável (sub=1 ~80 tris, 2 ~320, 3 ~1280)."""
    g = trimesh.creation.icosphere(subdivisions=sub, radius=1.0)
    g.apply_scale(radii)
    return m._add(g, color, pos, rot, **kw)


def L(m, a, b, r, color, **kw):
    """Tubo fino low-poly entre a e b."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    n = float(np.linalg.norm(d))
    g = trimesh.creation.capsule(height=max(n, 1e-4), radius=r, count=[6, 8])
    g.apply_transform(trimesh.geometry.align_vectors([0, 0, 1], d / n))
    g.apply_translation((a + b) / 2)
    return m._add(g, color, (0, 0, 0), (0, 0, 0), **kw)


def T(m, pos, major, minor, color, scale=(1, 1, 1), rot=(0, 0, 0), **kw):
    """Anel low-poly deitado em XZ, com escala não uniforme (elíptico)."""
    g = trimesh.creation.torus(major_radius=major, minor_radius=minor, major_sections=24, minor_sections=6)
    g.apply_transform(_rot_from_euler(-90, 0, 0))
    g.apply_scale(scale)
    return m._add(g, color, pos, rot, **kw)


def mir(fn, m, pos, *rest, **kw):
    fn(m, pos, *rest, **kw)
    kw2 = dict(kw)
    if "rot" in kw2:
        rx, ry, rz = kw2["rot"]
        kw2["rot"] = (rx, -ry, -rz)
    fn(m, (-pos[0], pos[1], pos[2]), *rest, **kw2)


def _base(m, corpo=AMARELO, olhos=True, bico_y=0.84, bico_z=0.38, topete=True):
    E(m, (0, 0.40, 0), (0.37, 0.36, 0.40), corpo, sub=3)               # corpo
    E(m, (0, 0.40, -0.38), (0.12, 0.10, 0.14), corpo, sub=2, rot=(-25, 0, 0))  # rabinho
    E(m, (0, 0.92, 0.06), (0.31, 0.29, 0.30), corpo, sub=3)            # cabeça
    E(m, (0, bico_y, bico_z), (0.15, 0.05, 0.13), LARANJA, sub=2)      # bico achatado
    E(m, (0, bico_y - 0.045, bico_z - 0.01), (0.12, 0.025, 0.10), "#E67E00", sub=1)
    mir(E, m, (0.37, 0.42, 0.0), (0.07, 0.19, 0.24), corpo, sub=2, rot=(0, 0, -12))  # asinhas
    mir(E, m, (0.15, 0.025, 0.16), (0.12, 0.04, 0.17), LARANJA, sub=2)  # patas
    mir(L, m, (0.15, 0.1, 0.1), (0.15, 0.04, 0.14), 0.05, LARANJA)
    if olhos:
        mir(E, m, (0.12, 0.99, 0.31), (0.055, 0.065, 0.04), "#FFFFFF", sub=2)
        mir(E, m, (0.12, 0.99, 0.345), (0.03, 0.04, 0.02), PRETO, sub=1)
    if topete:
        E(m, (0, 1.2, 0.08), (0.05, 0.09, 0.05), corpo, sub=1, rot=(15, 0, 0))
        E(m, (0.04, 1.18, 0.08), (0.04, 0.08, 0.04), corpo, sub=1, rot=(15, 0, -25))


# ---------- 1. clássico ----------
def _skin_classico(m):
    _base(m)
    mir(E, m, (0.2, 0.9, 0.3), (0.06, 0.04, 0.02), "#FF9E80", sub=1)  # bochechas
    E(m, (0, 0.55, 0.38), (0.16, 0.2, 0.05), "#FFF3B0", sub=2)         # barriguinha clara
    # gotas de brilho nos olhos
    mir(E, m, (0.135, 1.01, 0.36), (0.012, 0.012, 0.01), "#FFFFFF", sub=1)


# ---------- 2. detetive ----------
def _skin_detetive(m):
    _base(m, topete=False)
    cap = "#D9C7A0"
    # sobretudo bege
    E(m, (0, 0.40, 0.0), (0.405, 0.375, 0.44), cap, sub=3)
    E(m, (0, 0.2, -0.0), (0.42, 0.2, 0.46), cap, sub=2)
    E(m, (0, 0.62, 0.02), (0.30, 0.1, 0.30), "#C9B58A", sub=2)  # gola
    mir(E, m, (0.1, 0.62, 0.3), (0.07, 0.1, 0.03), "#C9B58A", sub=1, rot=(0, 0, 25))  # lapelas
    for y in (0.5, 0.36, 0.22):
        E(m, (0, y, 0.43), (0.03, 0.03, 0.015), "#6D4C41", sub=1)  # botões
    E(m, (0, 0.3, -0.42), (0.36, 0.3, 0.06), "#C9B58A", sub=2)     # capa nas costas
    mir(E, m, (0.39, 0.4, 0.0), (0.075, 0.19, 0.23), cap, sub=2, rot=(0, 0, -12))  # mangas/asas
    # chapéu deerstalker
    marrom, escuro = "#8D6E4B", "#5D4037"
    E(m, (0, 1.14, 0.05), (0.32, 0.17, 0.31), marrom, sub=3)
    E(m, (0, 1.03, 0.07), (0.33, 0.035, 0.33), escuro, sub=2)       # faixa
    E(m, (0, 1.045, 0.3), (0.2, 0.025, 0.14), escuro, sub=2, rot=(-10, 0, 0))  # aba frente
    E(m, (0, 1.045, -0.2), (0.2, 0.025, 0.12), escuro, sub=2, rot=(10, 0, 0))  # aba trás
    for (x, y, z) in [(0.12, 1.25, 0.15), (-0.12, 1.25, 0.15), (0.0, 1.29, 0.0), (0.2, 1.17, 0.0),
                      (-0.2, 1.17, 0.0), (0.0, 1.22, 0.24), (0.0, 1.2, -0.15)]:
        E(m, (x, y, z), (0.05, 0.03, 0.05), escuro, sub=1)           # xadrez
    E(m, (0, 1.32, 0.05), (0.035, 0.03, 0.035), escuro, sub=1)      # pompom
    # lupa
    L(m, (0.45, 0.35, 0.18), (0.55, 0.62, 0.3), 0.025, "#5D4037")
    m.torus((0.58, 0.76, 0.32), 0.12, 0.02, "#C9A227", rot=(90, 0, 0), metallic=0.6)
    E(m, (0.58, 0.76, 0.32), (0.115, 0.115, 0.012), "#B3E5FC", sub=2, roughness=0.1)
    # cachimbo de bolha
    L(m, (0.07, 0.8, 0.4), (0.16, 0.74, 0.46), 0.018, "#5D4037")
    E(m, (0.18, 0.76, 0.46), (0.04, 0.05, 0.04), "#5D4037", sub=1)
    E(m, (0.2, 0.86, 0.46), (0.05, 0.05, 0.05), "#E1F5FE", sub=1, roughness=0.1)


# ---------- 3. psicopato ----------
def _skin_psicopato(m):
    pale = "#F2E58A"
    _base(m, corpo=pale, olhos=False, topete=False, bico_y=0.9)
    # olhos arregalados, desiguais, pupilas minúsculas
    E(m, (0.11, 1.0, 0.31), (0.075, 0.085, 0.045), "#FFFFFF", sub=2)
    E(m, (0.115, 1.0, 0.35), (0.014, 0.014, 0.01), PRETO, sub=1)
    E(m, (-0.13, 1.0, 0.3), (0.105, 0.115, 0.05), "#FFFFFF", sub=2)
    E(m, (-0.11, 1.02, 0.345), (0.016, 0.016, 0.01), PRETO, sub=1)
    # veinhas vermelhas e olheiras
    for (x, y) in [(-0.19, 1.04), (-0.07, 1.07)]:
        L(m, (x, y, 0.345), (x + 0.03, y - 0.04, 0.355), 0.004, "#E53935")
    E(m, (0.11, 0.935, 0.3), (0.07, 0.02, 0.03), "#9E8FB3", sub=1)
    E(m, (-0.13, 0.925, 0.29), (0.09, 0.025, 0.03), "#9E8FB3", sub=1)
    # sobrancelhas inclinadas
    L(m, (0.03, 1.1, 0.3), (0.2, 1.14, 0.25), 0.018, PRETO)
    L(m, (-0.05, 1.12, 0.29), (-0.24, 1.07, 0.24), 0.018, PRETO)
    # sorriso torto
    L(m, (-0.16, 0.76, 0.26), (-0.05, 0.72, 0.31), 0.022, PRETO)
    L(m, (-0.05, 0.72, 0.31), (0.1, 0.76, 0.3), 0.012, PRETO)
    L(m, (0.1, 0.76, 0.3), (0.19, 0.83, 0.24), 0.012, PRETO)
    for x in (-0.07, 0.0, 0.07):
        E(m, (x, 0.735, 0.315), (0.014, 0.022, 0.01), "#FFFFFF", sub=1)  # dentinhos
    # penas despenteadas
    for (x, z, rz, rx, h) in [(0, 0.1, 0, 0, 0.16), (0.1, 0.05, -45, 0, 0.14), (-0.1, 0.08, 50, 10, 0.15),
                              (0.05, -0.05, -20, -30, 0.13), (-0.06, 0.2, 35, 30, 0.11), (0.14, 0.15, -70, 20, 0.1)]:
        m.cone((x, 1.17, z), 0.035, h, pale, rot=(rx, 0, rz), sections=8)
    # terno escuro, camisa, gravata vermelha
    E(m, (0, 0.40, 0.0), (0.395, 0.375, 0.43), "#263238", sub=3)
    E(m, (0, 0.2, 0.0), (0.41, 0.19, 0.45), "#263238", sub=2)
    E(m, (0, 0.52, 0.39), (0.08, 0.19, 0.03), "#ECEFF1", sub=2)         # camisa
    mir(E, m, (0.1, 0.55, 0.4), (0.06, 0.17, 0.025), "#1B2428", sub=1, rot=(0, 0, 15))  # lapelas
    E(m, (0, 0.63, 0.43), (0.04, 0.035, 0.03), "#C62828", sub=1)      # nó
    m.cone((0, 0.3, 0.44), 0.06, 0.32, "#C62828", rot=(0, 0, 0), sections=8)  # gravata
    mir(E, m, (0.39, 0.4, 0.0), (0.07, 0.18, 0.22), "#263238", sub=2, rot=(0, 0, -12))


# ---------- 4. jason ----------
def _skin_jason(m):
    _base(m, olhos=False, bico_y=0.8, bico_z=0.4, topete=False)
    # jaqueta verde-oliva escura
    oliva = "#4B5320"
    E(m, (0, 0.40, 0.0), (0.400, 0.375, 0.435), oliva, sub=3)
    E(m, (0, 0.2, 0.0), (0.415, 0.2, 0.455), oliva, sub=2)
    E(m, (0, 0.63, 0.04), (0.3, 0.09, 0.3), "#3A4119", sub=2)           # gola
    L(m, (0, 0.6, 0.43), (0, 0.3, 0.45), 0.012, "#2B2F12")            # zíper
    mir(E, m, (0.2, 0.28, 0.4), (0.09, 0.07, 0.04), "#3A4119", sub=1)   # bolsos
    mir(E, m, (0.39, 0.4, 0.0), (0.075, 0.19, 0.23), oliva, sub=2, rot=(0, 0, -12))
    # máscara de hóquei branca (genérica): oval cobrindo olhos/testa, bico livre embaixo
    E(m, (0, 1.0, 0.2), (0.255, 0.27, 0.19), "#F5F5F0", sub=3, roughness=0.4)
    # furos
    mir(E, m, (0.1, 1.04, 0.385), (0.04, 0.03, 0.02), PRETO, sub=1)
    mir(E, m, (0.15, 0.92, 0.36), (0.025, 0.025, 0.02), PRETO, sub=1)
    mir(E, m, (0.08, 0.9, 0.38), (0.025, 0.025, 0.02), PRETO, sub=1)
    # olhinhos brilhando por trás do furo
    mir(E, m, (0.1, 1.04, 0.395), (0.014, 0.014, 0.01), "#FFFFFF", sub=1)
    # marcas vermelhas em V
    L(m, (-0.07, 1.18, 0.36), (0.0, 1.1, 0.4), 0.014, "#C62828")
    L(m, (0.07, 1.18, 0.36), (0.0, 1.1, 0.4), 0.014, "#C62828")
    L(m, (0.17, 0.97, 0.33), (0.2, 0.9, 0.33), 0.012, "#C62828")
    L(m, (0.23, 0.97, 0.3), (0.2, 0.9, 0.33), 0.012, "#C62828")
    # tirinhas do elástico
    L(m, (0.24, 1.0, 0.2), (0.3, 1.0, 0.0), 0.012, "#BDBDBD")
    L(m, (-0.24, 1.0, 0.2), (-0.3, 1.0, 0.0), 0.012, "#BDBDBD")


# ---------- 5. pirata ----------
def _skin_pirata(m):
    _base(m, topete=False)
    # lenço vermelho de cintura e camisa listrada
    E(m, (0, 0.40, 0.0), (0.385, 0.375, 0.425), "#FAFAFA", sub=3)
    for y in (0.56, 0.46, 0.36, 0.26):
        k = (1 - ((y - 0.40) / 0.375) ** 2) ** 0.5
        T(m, (0, y, 0.0), 1.0, 0.045, "#1565C0", scale=(0.388 * k, 1, 0.428 * k))
    T(m, (0, 0.2, 0.0), 1.0, 0.12, "#B71C1C", scale=(0.325, 1, 0.362))
    E(m, (0.12, 0.14, 0.32), (0.04, 0.08, 0.03), "#B71C1C", sub=1, rot=(0, 0, 20))
    mir(E, m, (0.39, 0.4, 0.0), (0.07, 0.19, 0.23), AMARELO, sub=2, rot=(0, 0, -12))
    # moeda de ouro na asa
    m.cylinder((0.455, 0.35, 0.12), 0.07, 0.025, "#FFC107", rot=(0, 0, 90), metallic=0.6, roughness=0.3)
    # tapa-olho
    E(m, (-0.12, 0.99, 0.325), (0.085, 0.085, 0.04), PRETO, sub=2)
    L(m, (-0.05, 1.12, 0.3), (-0.26, 0.9, 0.16), 0.013, PRETO)
    L(m, (-0.2, 1.07, 0.2), (0.22, 1.1, 0.2), 0.013, PRETO)
    E(m, (0.12, 0.99, 0.31), (0.055, 0.065, 0.04), "#FFFFFF", sub=2)
    E(m, (0.12, 0.99, 0.345), (0.03, 0.04, 0.02), PRETO, sub=1)
    # chapéu pirata
    E(m, (0, 1.13, 0.05), (0.34, 0.14, 0.3), PRETO, sub=3)
    E(m, (0, 1.09, 0.06), (0.46, 0.04, 0.34), "#151515", sub=2)         # aba larga
    E(m, (0.0, 1.2, 0.0), (0.2, 0.08, 0.22), PRETO, sub=2)
    mir(E, m, (0.44, 1.12, 0.06), (0.05, 0.1, 0.2), "#151515", sub=1, rot=(0, 0, 40))  # pontas
    E(m, (0, 1.14, 0.34), (0.06, 0.06, 0.02), "#FAFAFA", sub=1)         # caveirinha
    E(m, (0, 1.115, 0.335), (0.035, 0.03, 0.02), "#FAFAFA", sub=1)
    mir(E, m, (0.02, 1.15, 0.355), (0.012, 0.014, 0.008), PRETO, sub=1)
    L(m, (-0.06, 1.1, 0.34), (0.06, 1.18, 0.34), 0.008, "#FAFAFA")
    L(m, (0.06, 1.1, 0.34), (-0.06, 1.18, 0.34), 0.008, "#FAFAFA")
    # brinco de ouro
    m.torus((0.3, 0.9, 0.06), 0.035, 0.008, "#FFC107", rot=(0, 90, 0), metallic=0.6)


# ---------- 6. ricaço ----------
def _skin_ricaco(m):
    _base(m, topete=False)
    # fraque
    E(m, (0, 0.40, 0.0), (0.385, 0.375, 0.425), "#37474F", sub=3)
    E(m, (0, 0.2, 0.0), (0.4, 0.19, 0.44), "#37474F", sub=2)
    E(m, (0, 0.5, 0.4), (0.11, 0.2, 0.03), "#FAFAFA", sub=2)            # camisa
    mir(E, m, (0.39, 0.4, 0.0), (0.07, 0.19, 0.23), AMARELO, sub=2, rot=(0, 0, -12))
    for y in (0.5, 0.4):
        E(m, (0, y, 0.43), (0.022, 0.022, 0.012), "#FFC107", sub=1, metallic=0.6)
    # gravata borboleta
    m.cone((0.0, 0.63, 0.41), 0.07, 0.13, "#C62828", rot=(0, 0, -90), sections=8)
    m.cone((0.0, 0.63, 0.41), 0.07, 0.13, "#C62828", rot=(0, 0, 90), sections=8)
    E(m, (0, 0.63, 0.4), (0.03, 0.03, 0.03), "#8E0000", sub=1)
    # cartola
    m.cylinder((0, 1.31, 0.06), 0.19, 0.28, "#1C1C1C", sections=20)
    m.cylinder((0, 1.17, 0.06), 0.33, 0.04, "#1C1C1C", sections=24)
    m.cylinder((0, 1.2, 0.06), 0.195, 0.07, "#C62828", sections=20)
    E(m, (0, 1.455, 0.06), (0.19, 0.02, 0.19), "#1C1C1C", sub=2)
    # monóculo + corrente
    m.torus((0.12, 0.99, 0.35), 0.075, 0.012, "#FFC107", rot=(90, 0, 0), metallic=0.7)
    E(m, (0.12, 0.99, 0.35), (0.07, 0.07, 0.008), "#E1F5FE", sub=2, roughness=0.1)
    L(m, (0.19, 0.95, 0.34), (0.3, 0.7, 0.3), 0.007, "#FFC107", metallic=0.7)
    # bigodinho
    mir(L, m, (0.04, 0.8, 0.46), (0.14, 0.82, 0.42), 0.012, "#5D4037")
    # saco de moedas com cifrão
    E(m, (0.42, 0.17, 0.4), (0.17, 0.17, 0.17), "#C8A165", sub=3)
    E(m, (0.42, 0.34, 0.4), (0.07, 0.05, 0.07), "#C8A165", sub=2)
    m.torus((0.42, 0.31, 0.4), 0.065, 0.015, "#8D6E3B")
    E(m, (0.46, 0.4, 0.4), (0.06, 0.03, 0.03), "#C8A165", sub=1, rot=(0, 0, 30))
    E(m, (0.38, 0.4, 0.4), (0.06, 0.03, 0.03), "#C8A165", sub=1, rot=(0, 0, -30))
    # $ dourado
    c, z = (0.42, 0.17), 0.575
    pts = [(0.05, 0.07), (-0.04, 0.08), (-0.05, 0.02), (0.0, 0.0), (0.05, -0.03), (0.04, -0.08), (-0.05, -0.07)]
    for p, q in zip(pts[:-1], pts[1:]):
        L(m, (c[0] + p[0], c[1] + p[1], z), (c[0] + q[0], c[1] + q[1], z), 0.012, "#FFC107", metallic=0.6)
    L(m, (c[0], c[1] + 0.1, z), (c[0], c[1] - 0.1, z), 0.009, "#FFC107", metallic=0.6)
    # moeda no chão
    m.cylinder((0.18, 0.015, 0.5), 0.07, 0.025, "#FFC107", rot=(70, 0, 0), metallic=0.6)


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
