#!/usr/bin/env python3
"""HD-2D, pós do cenário: névoa por profundidade, tilt-shift (miniatura), feixes de luz, bloom, gradação fria/quente
e vinheta. Entrada: fundo.png + profundidade.png de diorama.py. Saída: fundo_hd2d.png (camada estática do palco).
Uso: python3 pos_fundo.py CENA_DIR
"""
import sys, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

d = pathlib.Path(sys.argv[1])
img = Image.open(d / "fundo.png").convert("RGB"); W, H = img.size
z = np.asarray(Image.open(d / "profundidade.png").convert("L")).astype(np.float32) / 255  # 0 perto .. 1 longe
q = lambda im, r: im.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(r / 4)).resize((W, H), Image.BILINEAR)
base = np.asarray(img).astype(np.float32) / 255
zs = np.asarray(q(Image.fromarray((z * 255).astype(np.uint8)), 24)).astype(np.float32) / 255  # névoa sem silhueta dura
# tilt-shift: foco na faixa do palco (profundidade do centro), borra perto e longe
zf = z[int(H * 0.82), W // 2]
desf = np.clip(np.abs(z - zf) * 3.2 - 0.05, 0, 1)
y = np.linspace(0, 1, H)[:, None]
desf = np.maximum(desf, np.clip((y - 0.86) * 6, 0, 1))  # base da tela sempre desfocada (grama em primeiro plano)
b1 = np.asarray(q(img, 9)).astype(np.float32) / 255
b2 = np.asarray(q(img, 52)).astype(np.float32) / 255
k = desf[..., None]
out = np.where(k < 0.5, base * (1 - k * 2) + b1 * (k * 2), b1 * (2 - k * 2) + b2 * (k * 2 - 1))
# névoa azulada por profundidade (mais densa no fundo e perto do chão)
nevoa = np.array([0.30, 0.45, 0.62])
f = np.clip((np.maximum(z, zs) * 0.5 + zs * 0.5 - 0.18) * 1.15, 0, 0.58)[..., None] ** 1.3
out = out * (1 - f) + nevoa * f
# gradação: sombras frias, meios-tons levemente quentes, contraste
lum = out.mean(-1, keepdims=True)
w = np.clip((lum - 0.15) / 0.45, 0, 1); w = w * w * (3 - 2 * w)
out = out * (np.array([0.84, 0.95, 1.12]) * (1 - w) + np.array([1.02, 0.99, 0.96]) * w)
out = np.clip((out - 0.03) * 1.12, 0, 1)
# feixes de luz (god rays) vindos de cima à esquerda
raios = Image.new("L", (W, H), 0); g = ImageDraw.Draw(raios)
for x0, larg, a in ((180, 90, 70), (420, 140, 90), (700, 70, 55), (900, 120, 60)):
    g.polygon([(x0, -10), (x0 + larg, -10), (x0 + larg + 380, H * 0.82), (x0 + 380, H * 0.82)], fill=a)
raios = np.asarray(raios.filter(ImageFilter.GaussianBlur(28))).astype(np.float32)[..., None] / 255
out = out + raios * np.array([0.45, 0.62, 0.80]) * 0.55 * (1 - y[..., None] * 0.6)
# bloom
br = np.clip(out - 0.62, 0, 1)
bl = np.asarray(q(Image.fromarray((br * 255).astype(np.uint8)), 36)).astype(np.float32) / 255
out = out + bl * np.array([0.8, 1.1, 1.35]) * 0.75
# brilho do cristal guardião (fonte de luz ciana do palco)
import json
palco = json.loads((d / "palco.json").read_text()) if (d / "palco.json").exists() else None
if palco:
    cx, cy = palco["luzes"]["cristal"]
    rr = np.sqrt((xx_ := np.arange(W)[None, :] - cx) ** 2 + ((np.arange(H)[:, None] - cy) * 1.3) ** 2)
    out = out + (np.exp(-(rr / 60) ** 2) * 0.55 + np.exp(-(rr / 190) ** 2) * 0.22)[..., None] * np.array([0.35, 0.80, 1.0])
# vinheta
yy, xx = np.mgrid[0:H, 0:W]
v = 1 - 0.60 * (((xx - W / 2) / (W * .66)) ** 2 + ((yy - H * 0.55) / (H * .70)) ** 2)
out = out * np.clip(v, 0.25, 1)[..., None] * 0.86
Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(d / "fundo_hd2d.png")
print("ok", d / "fundo_hd2d.png")
