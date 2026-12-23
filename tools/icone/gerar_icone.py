#!/usr/bin/env python3
"""Gera o ícone do app (camadas do ícone adaptativo) a partir das ilustrações de Images_gpt.

Uso, na raiz do repositório:
  python3 tools/icone/gerar_icone.py --previa DIR            # folha comparativa de todas as opções
  python3 tools/icone/gerar_icone.py --instalar dragao       # grava as camadas em app/src/main/res

Medidas em dp do ícone adaptativo: tela 108x108, visível 72x72 no centro, área segura = círculo de 66.
"""
import argparse
import math
import os
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as ndi

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "mascotes", "sprites"))
from recortar import recortar_quadrante, remover_fundo  # noqa: E402

E = 12  # px por dp na arte mestre
N = 108 * E
FONTE = os.environ.get("ICONE_FONTE", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
CONTORNO = (24, 14, 40)

# foco = ponto da ilustração (fração do quadrante) que cai em `em` (dp); escala = largura do quadrante em dp
TEAL = ((0x7C, 0xEE, 0xD6), (0x06, 0x5F, 0x62))
OPCOES = {
    "dragao": dict(grade=1, q=0, foco=(0.76, 0.27), em=(56, 46), escala=92, moeda=(61.5, 73.5, 12.2),
                   fundo=TEAL, olhos=[(0.80, 0.28, 0.91, 0.355), (0.38, 0.02, 0.92, 0.30)], mono="silhueta"),
    "pato": dict(grade=6, q=0, foco=(0.60, 0.24), em=(54.5, 44), escala=67, moeda=(60, 74, 12.2),
                 fundo=TEAL, olhos=[(0.42, 0.10, 0.92, 0.36)], mono="tracos"),
    "ricaco": dict(grade=7, q=1, foco=(0.52, 0.25), em=(54, 44.5), escala=70, moeda=(59, 74, 12.2),
                   fundo=TEAL, olhos=[(0.30, 0.22, 0.75, 0.42)], mono="tracos", corte=0.03),
}


def personagem(o):
    img = Image.open(f"Images_gpt/grade_{o['grade']:02d}.png")
    quad, _ = recortar_quadrante(img, o["q"])
    alfa, rgb = remover_fundo(np.asarray(quad.convert("RGB")))[:2]
    arr = np.dstack([np.clip(rgb, 0, 255), np.clip(alfa, 0, 1) * 255]).astype(np.uint8)
    im = Image.fromarray(arr, "RGBA")
    caixa = im.getchannel("A").point(lambda v: 255 * (v > 40)).getbbox()
    im, orig = im.crop(caixa), quad.convert("RGBA").crop(caixa)
    # o recorte por cor apaga o branco dos olhos: dentro dessas caixas os furos voltam a ser opacos
    for x0, y0, x1, y1 in o["olhos"]:
        cx = tuple(round(v * t) for v, t in zip((x0, y0, x1, y1), im.size * 2))
        a = np.asarray(im.getchannel("A")) > 128
        furo = ndi.binary_fill_holes(ndi.binary_closing(a, iterations=2)) & ~ndi.binary_erosion(a, iterations=2)
        m = np.zeros(a.shape, np.uint8)
        m[cx[1]:cx[3], cx[0]:cx[2]] = furo[cx[1]:cx[3], cx[0]:cx[2]] * 255
        im.paste(orig, (0, 0), Image.fromarray(m))
    k = o["escala"] * E / im.width
    personagem.proporcao = im.height / im.width
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    tela = Image.new("RGBA", (N, N))
    tela.paste(im, (round(o["em"][0] * E - o["foco"][0] * im.width), round(o["em"][1] * E - o["foco"][1] * im.height)))
    return tela


def moeda(o):
    cx, cy, r = (v * E for v in o["moeda"])
    m = Image.new("RGBA", (N, N))
    d = ImageDraw.Draw(m)

    def disco(raio, cor, dx=0, dy=0):
        d.ellipse((cx - raio + dx, cy - raio + dy, cx + raio + dx, cy + raio + dy), fill=cor)

    disco(r, CONTORNO)
    disco(r - 1.1 * E, (0xE0, 0x8A, 0x0C))
    disco(r - 1.7 * E, (0xFF, 0xC9, 0x2E), -0.3 * E, -0.5 * E)
    disco(r - 3.1 * E, (0xD9, 0x7F, 0x08))
    disco(r - 3.6 * E, (0xFF, 0xD9, 0x4F), 0.2 * E, 0.3 * E)
    d.arc((cx - r + 2.1 * E, cy - r + 1.9 * E, cx + r - 2.1 * E, cy + r - 2.1 * E), 195, 262, fill=(255, 250, 215), width=round(0.9 * E))
    f = ImageFont.truetype(FONTE, round(r * 0.88))
    d.text((cx, cy + 0.2 * E), "R$", font=f, fill=(0x6B, 0x35, 0x00), anchor="mm", stroke_width=round(0.25 * E), stroke_fill=(0x6B, 0x35, 0x00))
    return m


def disco_mascara(o, folga):
    cx, cy, r = (v * E for v in o["moeda"])
    r += folga * E
    m = Image.new("L", (N, N))
    ImageDraw.Draw(m).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    return m


def frente(o):
    p = personagem(o)
    # halo claro fino: separa o personagem do fundo em tamanho pequeno
    a = p.getchannel("A")
    halo = a.resize((N // 4, N // 4)).filter(ImageFilter.GaussianBlur(1.1 * E / 4)).resize((N, N)).point(lambda v: min(255, int(v * 1.5)))
    base = Image.new("RGBA", (N, N), (255, 255, 255, 0))
    base.putalpha(halo.point(lambda v: int(v * 0.55)))
    base.alpha_composite(p)
    sombra = Image.new("RGBA", (N, N), CONTORNO + (0,))
    sombra.putalpha(ImageChops.multiply(ImageChops.offset(disco_mascara(o, 0.6), 0, E).filter(ImageFilter.GaussianBlur(E)), a).point(lambda v: int(v * 0.6)))
    base.alpha_composite(sombra)
    base.alpha_composite(moeda(o))
    return base


def fundo(o):
    y, x = np.mgrid[0:N, 0:N] / N
    t = np.clip(np.hypot(x - 0.5, y - 0.40) / 0.62, 0, 1)[..., None]
    c = np.array(o["fundo"][0]) * (1 - t) + np.array(o["fundo"][1]) * t
    return Image.fromarray(c.astype(np.uint8), "RGB")


def mono(o):
    """Silhueta para os ícones com tema (Android 13+): traços escuros internos viram recortes."""
    p = personagem(o)
    lum = p.convert("L").filter(ImageFilter.GaussianBlur(0.25 * E))
    a = np.asarray(p.getchannel("A")) / 255.0
    l = np.asarray(lum) / 255.0
    corte = o.get("corte", 0.25)
    if o["mono"] == "silhueta":  # personagem escuro: silhueta cheia, só o olho recortado
        x0, y0, x1, y1 = o["olhos"][0]
        w, h = o["escala"] * E, o["escala"] * E * personagem.proporcao
        ox, oy = o["em"][0] * E - o["foco"][0] * w, o["em"][1] * E - o["foco"][1] * h
        olho = np.zeros_like(a)
        fx = slice(int(oy + y0 * h), int(oy + y1 * h)), slice(int(ox + x0 * w), int(ox + x1 * w))
        olho[fx] = np.clip((l[fx] - 0.45) / 0.1, 0, 1)
        val = a * (1 - olho)
    else:
        val = a * np.clip((l - corte) / 0.10, 0, 1)
    val[np.asarray(disco_mascara(o, 1.2)) > 0] = 0
    m = Image.fromarray((val * 255).astype(np.uint8))
    m.paste(255, (0, 0), disco_mascara(o, -0.4))
    cx, cy, r = (v * E for v in o["moeda"])
    ImageDraw.Draw(m).text((cx, cy), "R$", font=ImageFont.truetype(FONTE, round(r * 0.95)), fill=0, anchor="mm", stroke_width=round(0.2 * E), stroke_fill=0)
    out = Image.new("RGBA", (N, N), (255, 255, 255, 0))
    out.putalpha(m)
    return out


# ------------------------------------------------------------------ prévia
def recorte(im, forma, px):
    v = im.crop((18 * E, 18 * E, 90 * E, 90 * E))
    s = v.width
    m = Image.new("L", (s, s))
    d = ImageDraw.Draw(m)
    if forma == "circulo":
        d.ellipse((0, 0, s, s), fill=255)
    else:
        n = 5
        pts = []
        for i in range(720):
            t = i * math.pi / 360
            c, k = math.cos(t), math.sin(t)
            pts.append((s / 2 * (1 + math.copysign(abs(c) ** (2 / n), c)), s / 2 * (1 + math.copysign(abs(k) ** (2 / n), k))))
        d.polygon(pts, fill=255)
    v = v.convert("RGBA")
    v.putalpha(m)
    return v.resize((px, px), Image.LANCZOS)


def composto(o):
    f = fundo(o).convert("RGBA")
    f.alpha_composite(frente(o))
    return f


def tematico(o, cor, bg):
    f = Image.new("RGBA", (N, N), bg + (255,))
    c = Image.new("RGBA", (N, N), cor + (0,))
    c.putalpha(mono(o).getchannel("A"))
    f.alpha_composite(c)
    return f


def previa(pasta):
    os.makedirs(pasta, exist_ok=True)
    W = Image.new("RGB", (1500, 340 * len(OPCOES)), (236, 239, 241))
    ImageDraw.Draw(W).rectangle((980, 0, 1500, W.height), fill=(22, 26, 32))
    for i, (nome, o) in enumerate(OPCOES.items()):
        c, y = composto(o), 340 * i + 20
        c.save(os.path.join(pasta, f"{nome}_mestre.png"))
        x = 20
        for forma, px in (("squircle", 300), ("circulo", 300), ("squircle", 144), ("circulo", 96), ("circulo", 48)):
            t = recorte(c, forma, px)
            W.paste(t, (x, y), t)
            x += px + 14
        t = recorte(c, "squircle", 144)
        W.paste(t, (1010, y), t)
        for k, (cor, bg) in enumerate((((0x1B, 0x4B, 0x8F), (0xD6, 0xE3, 0xFF)), ((0xD6, 0xE3, 0xFF), (0x1F, 0x2A, 0x3C)))):
            t = recorte(tematico(o, cor, bg), "circulo", 144)
            W.paste(t, (1170 + 160 * k, y), t)
    W.save(os.path.join(pasta, "comparativo.png"))


# --------------------------------------------------------------- instalar
def instalar(nome):
    o = OPCOES[nome]
    res = "app/src/main/res"
    camadas = {"ic_launcher_foreground": frente(o), "ic_launcher_monochrome": mono(o), "ic_launcher_background": fundo(o)}
    for dens, k in (("mdpi", 1), ("hdpi", 1.5), ("xhdpi", 2), ("xxhdpi", 3), ("xxxhdpi", 4)):
        d = f"{res}/mipmap-{dens}"
        os.makedirs(d, exist_ok=True)
        for arq, im in camadas.items():
            im.resize((round(108 * k),) * 2, Image.LANCZOS).save(f"{d}/{arq}.webp", quality=92, method=6)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--previa")
    ap.add_argument("--instalar", choices=OPCOES)
    a = ap.parse_args()
    if a.previa:
        previa(a.previa)
    if a.instalar:
        instalar(a.instalar)
