#!/usr/bin/env python3
"""Constantes compartilhadas do dragão-besta (modelo `dragao_besta.py` e esqueleto `esqueleto_toon.py`).

Sem bpy. Unidades do MODELO ("BU"): x direita, y cima, z frente (glTF); pés em y = 0. Na saída o modelo é multiplicado
por ESC (altura total com asas ~1,0). As sete skins usam EXATAMENTE a mesma postura/esqueleto, só variam os detalhes;
por isso o esqueleto lê as juntas daqui em vez de deduzi-las da malha.

Rodada 2: besta ROBUSTA e semi-ereta (tronco ~65-70 graus, peito enorme), apoiada em patas traseiras digitígradas grossas,
patas dianteiras erguidas em guarda à frente do peito, pescoço curto e grosso em S, cabeça grande, cauda grossa e mais curta
curvada para cima do lado -X (visível na câmera 3/4 do HD-2D), asas ENORMES abertas para cima/lados (4 dedos).
"""
ESC = 0.44          # BU -> unidades finais do glb
LADO_CAUDA = -1     # a cauda curva para -x (câmera do HD-2D enxerga o lado -x do personagem)

# ---- coluna (x = 0): quadril -> tronco -> pescoço (3 ossos) -> cabeça
QUADRIL = (0.0, 0.50, -0.22)
MEIO = (0.0, 0.74, -0.12)
PEITO = (0.0, 1.00, 0.00)
PESC = [(0.0, 1.00, 0.02), (0.0, 1.13, 0.18), (0.02, 1.26, 0.28), (0.07, 1.38, 0.32)]   # base, j1, j2, cabeça
CABECA_J = PESC[-1]
CABECA_PITCH = 14.0     # graus: focinho para baixo
CABECA_YAW = 30.0       # graus para +x (virada para o lado oposto ao da cauda: lê melhor o perfil do focinho)

# ---- cauda (4 ossos), grossa, base no quadril; curva para -x e sobe com a ponta para cima
CAUDA = [(0.0, 0.50, -0.24), (-0.02, 0.38, -0.48), (-0.15, 0.27, -0.70), (-0.40, 0.22, -0.82), (-0.68, 0.28, -0.74),
         (-0.92, 0.42, -0.58), (-1.06, 0.60, -0.42), (-1.08, 0.76, -0.30)]
CAUDA_R = [0.215, 0.190, 0.160, 0.132, 0.106, 0.082, 0.060, 0.040]
CAUDA_OSSOS = [0, 2, 4, 6, 7]            # índices da curva onde ficam as juntas (rabo..rabo4)

# ---- patas dianteiras (por lado, x positivo; o lado -x espelha): ombro, cotovelo, pulso, mão (em guarda, erguidas)
BRACO = [(0.32, 0.98, 0.08), (0.50, 0.80, 0.16), (0.47, 0.82, 0.40), (0.45, 0.86, 0.54)]
# ---- patas traseiras: quadril, joelho, jarrete (tornozelo), base dos dedos, ponta dos dedos
PERNA = [(0.25, 0.58, -0.20), (0.36, 0.35, 0.07), (0.29, 0.17, -0.14), (0.28, 0.05, 0.10), (0.28, 0.015, 0.27)]
# ---- asas ENORMES: raiz (omoplata), cotovelo, pulso; pontas dos 4 dedos (de cima para baixo)
ASA = dict(raiz=(0.14, 1.08, -0.10), cot=(0.422, 1.318, -0.144), pulso=(0.721, 1.608, -0.206))
ASA_PONTAS = [(1.049, 1.993, -0.28), (1.378, 1.648, -0.309), (1.312, 1.186, -0.309), (0.953, 0.99, -0.294)]
CABECA_ESC = 2.05
CABECA_ZS = 0.70        # encurta o focinho (cabeça grande, mas ainda de réptil)
ASA_FLANCO = (0.22, 0.76, -0.14)


def espelha(p):
    return (-p[0], p[1], p[2])


def cabeca_dir():
    """Direção (x, y, z) do eixo do focinho no referencial do modelo (pitch para baixo, depois yaw para +x)."""
    import math
    p, y = math.radians(CABECA_PITCH), math.radians(CABECA_YAW)
    return (math.cos(p) * math.sin(y), -math.sin(p), math.cos(p) * math.cos(y))
