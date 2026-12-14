"""KIT dos cenarios HD-2D: contexto de camada, metadados (luzes/fontes/emissores/vivos), pos-processamento e saida WebP.

Um TEMA (tools/cenarios2d/temas/<tema>.py) declara AMBIENTES = {"trabalho": Amb(...), "lazer": ..., "casa": ..., "comer": ...}.
Cada Amb tem 5 funcoes de camada f(c) (longe, fundo, chao, meio, frente) que desenham em c.L (pix.Layer) usando as
funcoes do kit (ceus.py, arq.py, chaos.py, props_base.py ...). As funcoes do kit registram sozinhas as luzes/fontes
(c.luz / c.fonte) -> o gerar.py escreve o json de metadados que vira Kotlin (gerar_kotlin.py).
Coordenadas: layer longe 512 (fator .25), fundo 768 (.6), chao/meio 1024 (1.0), frente 1280 (1.35); altura 448; pes em y=392.
"""
from __future__ import annotations

import io
import os
from dataclasses import dataclass, field

import numpy as np
from PIL import Image

import mundo
import pix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
ASSETS = os.path.join(ROOT, "app/src/main/assets/cenarios2d")
META = os.path.join(HERE, "meta")
AMBIENTES = ["trabalho", "lazer", "casa", "comer"]
ORDEM = ["longe", "fundo", "chao", "meio", "frente"]
YH = mundo.YH
GY = 372          # base padrao dos props do palco (pes do mascote em 392: props ficam um pouco atras)
Y_CHAO = mundo.Y_CHAO
PLANO = {"longe": "LONGE", "fundo": "FUNDO", "chao": "MEIO", "meio": "MEIO", "frente": "MEIO"}


def hexa(c):
    return pix.hx(c) if isinstance(c, str) else tuple(c)


def para_hex(c):
    c = hexa(c)
    return "#%02X%02X%02X" % tuple(int(max(0, min(255, v))) for v in c)


@dataclass
class Amb:
    """Um ambiente: 5 camadas + metadados estaticos.  post: 'int' (sala) ou 'ext' (ao ar livre)."""
    longe: callable
    fundo: callable
    chao: callable
    meio: callable
    frente: callable
    post: str = "int"
    reserva: tuple = ("#10152E", "#2C3158")      # cor de reserva (topo, base) enquanto o webp nao carrega
    luz: tuple = ("#FFFFFF", "#101830")          # cor da luz principal e da sombra do mascote
    emissores: list = field(default_factory=list)  # [emissor(...)]
    vivos: list = field(default_factory=list)      # [vivo(...)]


def emissor(tipo, n, x0, y0, x1, y1, cor, cor2=None, tam=1.0, periodo=6.0, frente=False, alfa=1.0, plano="MEIO"):
    """tipo: RUNA BRILHO NUVEM VENTO FOLHA BRASA FAISCA VAGALUME VAPOR. Coordenadas na camada do plano (MEIO = mundo)."""
    return dict(tipo=tipo, n=n, x0=x0, y0=y0, x1=x1, y1=y1, cor=para_hex(cor), cor2=para_hex(cor2 or cor), tam=tam,
                periodo=periodo, frente=frente, alfa=alfa, plano=plano)


def vivo(tipo, plano="MEIO", x=0.0, y=0.0, a=0.0, b=0.0, cor="#FFFFFF", cor2=None, n=1, alfa=1.0, seed=1, periodo=6.0, frente=False, plus=False):
    """Elemento vivo desenhado em codigo (CenarioVivo.kt). tipo: CHAMA COLUNA CRISTAL NUVENS PASSAROS FEIXE NEVE ESTRELAS
    COMETA SOBE (a, b = parametros do tipo; ver KIT.md). Para NEVE/SOBE/ESTRELAS/CRISTAL a regiao e x..x+a, y..y+b.
    frente=True: coordenadas da JANELA 0..320 (desenha por cima do mascote). plus=True: mistura aditiva (brilho)."""
    return dict(tipo=tipo, plano=plano, x=x, y=y, a=a, b=b, cor=para_hex(cor), cor2=para_hex(cor2 or cor), n=n, alfa=alfa,
                seed=seed, periodo=periodo, frente=frente, plus=plus)


class Ctx:
    """Contexto de uma camada em construcao."""

    def __init__(self, tema, amb, camada, pal, meta, seed=1):
        self.tema, self.amb, self.camada, self.pal = tema, amb, camada, pal
        self.plano = PLANO[camada]
        self.meta = meta
        self.rng = np.random.default_rng(seed)
        self.L = pix.Layer(opaque=(camada == "longe"))
        self.W, self.H = pix.W, pix.H

    # ---- paleta
    def p(self, chave, padrao=None):
        v = self.pal.get(chave, padrao)
        return hexa(v) if v is not None else None

    # ---- metadados (so camadas longe/fundo/chao/meio contam; a frente nao tem luz)
    def luz(self, x, y, raio, cor, forca=0.5, tipo="PULSO", plano=None):
        if self.camada == "frente":
            return
        self.meta["luzes"].append(dict(x=float(x), y=float(y), raio=float(raio), cor=para_hex(cor), forca=float(forca), tipo=tipo, plano=plano or self.plano))

    def fonte(self, x, y, cor, forca, raio, prof=60.0, tremor=0.5, solar=False, plano=None):
        if self.camada == "frente":
            return
        self.meta["fontes"].append(dict(x=float(x), y=float(y), cor=para_hex(cor), forca=float(forca), raio=float(raio), prof=float(prof),
                                        tremor=float(tremor), solar=bool(solar), plano=plano or self.plano))

    def ilumina(self, x, y, raio, cor, forca=0.5, tipo="PULSO", prof=40.0, tremor=0.4, solar=False, glow=0.0):
        """Luz assada (opcional) + LuzCenario viva + FonteLuz que tinge o mascote."""
        if glow:
            self.L.glow(x, y, raio * 0.8, hexa(cor), glow)
        self.luz(x, y, raio, cor, forca, tipo)
        self.fonte(x, y, cor, min(1.0, forca * 1.1), raio * 5.5, prof, tremor, solar)


# ------------------------------------------------------------------------------------------------ pos-processamento
def _bl(f):
    return f


def posts(kind):
    if kind == "ext":
        return {
            "longe": dict(blur=lambda y: 1.4, bloom=1.0, vignette=0.15),
            "fundo": dict(blur=lambda y: 0.8, bloom=1.0),
            "chao": dict(blur=lambda y: 0.0, bloom=0.8),
            "meio": dict(blur=lambda y: 0.0, bloom=0.9),
            "frente": dict(blur=lambda y: 3.2, bloom=0.8),
        }
    return {
        "longe": dict(blur=lambda y: 1.6, bloom=0.9, vignette=0.2),
        "fundo": dict(blur=lambda y: 0.5, bloom=0.9, vignette=0.0),
        "chao": dict(blur=lambda y: 1.0 * max(0, 1 - (y - YH) / 40), bloom=0.9, vignette=0.0),
        "meio": dict(blur=lambda y: 0.0, bloom=0.8, vignette=0.0),
        "frente": dict(blur=lambda y: 3.4, bloom=0.7, vignette=0.0),
    }


def construir_camada(tema, amb, camada, spec, pal, meta):
    """Desenha e pos-processa uma camada; devolve a imagem RGBA."""
    w = mundo.LAYER_W[camada]
    pix.init(w, mundo.MH)
    seed = (sum(ord(ch) for ch in tema + amb + camada) * 7919) % 100000
    c = Ctx(tema, amb, camada, pal, meta, seed)
    getattr(spec, camada)(c)
    p = posts(spec.post)[camada]
    sig = p["blur"]
    if any(sig(y) > 0 for y in range(pix.H)):
        pix.tiltshift(c.L, sig)
    return pix.finalize(c.L, bloom=p["bloom"], vignette=p.get("vignette", 0.0))


# ------------------------------------------------------------------------------------------------ saida WebP
def salvar_webp(im: Image.Image, caminho: str, camada: str) -> int:
    """longe/fundo: com perda q88; chao/meio/frente (alfa): o menor entre sem perda e q90. Devolve bytes."""
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    cand = []
    b = io.BytesIO(); im.save(b, "WEBP", quality=88, method=6); cand.append(b.getvalue())
    if camada not in ("longe",):
        if camada != "fundo":
            b = io.BytesIO(); im.save(b, "WEBP", quality=90, method=6, exact=False); cand = [b.getvalue()]
        b2 = io.BytesIO(); im.save(b2, "WEBP", lossless=True, quality=100, method=6); cand.append(b2.getvalue())
        data = min(cand, key=len) if camada != "fundo" else cand[0]
    else:
        data = cand[0]
    with open(caminho, "wb") as f:
        f.write(data)
    return len(data)


def meta_vazia():
    return dict(luzes=[], fontes=[], emissores=[], vivos=[])
