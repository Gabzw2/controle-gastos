#!/usr/bin/env python3
"""Tiras de conferência do Andar e do Voar (usam os PNG do harness e feet.json de cada loop).

uso: python3 -I tira_andar_voar.py --src /tmp/piloto_av2 --out /mnt/project-files/mascotes-previas/piloto_negro_andar_voar
 tira_andar.png: 8 quadros de 1 ciclo. Linha 1: como aparece (no lugar) com linha de chão e a posição dos pés (cheio = apoio, vazado =
 balanço). Linha 2: o mesmo ciclo com o MUNDO parado (cada quadro deslocado pelo que o chão rolou): as marcas do piso e as linhas
 pontilhadas dos pés de apoio ficam no mesmo lugar. Linha 3: x de cada pé no mundo ao longo do ciclo (trechos retos = pé parado).
 tira_voar.png: 12 quadros do ciclo de voo (2 batidas + planeio) com a linha do chão: corpo e pés acima do chão, sombra/anel no chão.
"""
import argparse
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont

ESCALA = 230.0 * (640.0 / 320.0) / 320.0   # px de tela por px de arte (LADO_SPRITE * cobrir / tam)
WALK_T, STRIDE, DUTY = 1.2, 30.0, 0.62
V = STRIDE / (DUTY * WALK_T)               # px de arte/s
FASE = [0.0, 0.5, 0.5, 0.0]                # TP, TL, DP, DL
COR = [(255, 90, 90), (255, 170, 60), (80, 210, 255), (110, 230, 120)]
NOME = ["traseira perto", "traseira longe", "dianteira perto", "dianteira longe"]
GROUND_Y = 560


def fonte(sz):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def tira_andar(src, out):
    d = os.path.join(src, "gait", "andar_d_sem")
    feet = json.load(open(os.path.join(d, "feet.json")))
    n = len(feet)
    idx = [int(i * n / 8) for i in range(8)]
    box = (60, 170, 600, 620)
    S = 0.62
    cw, ch = int((box[2] - box[0]) * S), int((box[3] - box[1]) * S)
    f = fonte(15)
    W = cw * 8
    img = Image.new("RGB", (W, ch * 2 + 330 + 70), (16, 16, 22))
    dr = ImageDraw.Draw(img)
    dr.text((10, 6), "ANDAR (ciclo de 1,2 s, 8 de 36 quadros) · linha 1: no lugar, o chão rola · cheio = pé no chão (apoio), vazado = pé no ar (balanço)", fill=(230, 230, 240), font=f)
    y0 = 30
    shift_total = []
    for c, i in enumerate(idx):
        im = Image.open(os.path.join(d, "%03d.png" % i)).convert("RGB")
        t = i / 30.0
        # linha 1: no lugar
        cell = im.crop(box).resize((cw, ch), Image.LANCZOS)
        d2 = ImageDraw.Draw(cell)
        gy = (GROUND_Y - box[1]) * S
        d2.line([(0, gy), (cw, gy)], fill=(255, 235, 120), width=2)
        for k in range(4):
            fx, fy = feet[i][k * 2], feet[i][k * 2 + 1]
            ph = ((t / WALK_T - FASE[k]) % 1.0)
            apoio = ph < DUTY
            px, py = (fx - box[0]) * S, (fy - box[1]) * S
            r = 7
            if apoio:
                d2.ellipse([px - r, py - r, px + r, py + r], fill=COR[k], outline=(0, 0, 0), width=2)
            else:
                d2.ellipse([px - r, py - r, px + r, py + r], outline=COR[k], width=3)
        d2.text((6, 4), "t=%.2f s" % t, fill=(255, 255, 255), font=f)
        img.paste(cell, (c * cw, y0))
    # linha 2: mundo parado
    y1 = y0 + ch + 28
    dr.text((10, y1 - 22), "linha 2: o mesmo ciclo com o MUNDO parado (cada quadro deslocado pelo que o chão rolou): as marcas do piso e as linhas dos pés de apoio não saem do lugar", fill=(230, 230, 240), font=f)
    ref = {}
    for c, i in enumerate(idx):
        im = Image.open(os.path.join(d, "%03d.png" % i)).convert("RGB")
        t = i / 30.0
        sh = V * t * ESCALA                      # o chão já rolou sh px para a esquerda: devolve
        shifted = Image.new("RGB", im.size, (14, 14, 18))
        shifted.paste(im, (int(round(sh)), 0))
        cell = shifted.crop(box).resize((cw, ch), Image.LANCZOS)
        d2 = ImageDraw.Draw(cell)
        gy = (GROUND_Y - box[1]) * S
        d2.line([(0, gy), (cw, gy)], fill=(255, 235, 120), width=2)
        for k in range(4):
            fx, fy = feet[i][k * 2] + sh, feet[i][k * 2 + 1]
            ph = ((t / WALK_T - FASE[k]) % 1.0)
            apoio = ph < DUTY
            px, py = (fx - box[0]) * S, (fy - box[1]) * S
            if apoio:
                key = (k, int(((t / WALK_T - FASE[k]) // 1.0)))
                ref.setdefault(key, px)
                xr = ref[key]
                for yy in range(int(py) - 70, int(py) + 14, 8):
                    d2.line([(xr, yy), (xr, yy + 4)], fill=COR[k], width=2)
                d2.ellipse([px - 6, py - 6, px + 6, py + 6], fill=COR[k], outline=(0, 0, 0), width=2)
            else:
                d2.ellipse([px - 6, py - 6, px + 6, py + 6], outline=COR[k], width=3)
        img.paste(cell, (c * cw, y1))
    # linha 3: x de cada pé no mundo
    y2 = y1 + ch + 10
    fig, ax = plt.subplots(figsize=(W / 100, 3.1), dpi=100)
    fig.patch.set_facecolor("#101016"); ax.set_facecolor("#101016")
    for k in range(4):
        xs, ts = [], []
        for i in range(n * 2):
            ii = i % n
            t = i / 30.0
            xs.append(feet[ii][k * 2] + V * t * ESCALA); ts.append(t)
        ph = [((t / WALK_T - FASE[k]) % 1.0) for t in ts]
        # segmentos de apoio em traço grosso, balanço fino
        a = 0
        while a < len(ts) - 1:
            b = a
            st = ph[a] < DUTY
            while b + 1 < len(ts) and (ph[b + 1] < DUTY) == st and ph[b + 1] >= ph[b] - 1e-9 + (0 if st else 0):
                b += 1
            b = max(b, a + 1)
            ax.plot(ts[a:b + 1], xs[a:b + 1], color=[c / 255 for c in COR[k]], lw=3.2 if st else 1.2, alpha=1 if st else 0.55,
                    label=NOME[k] if a == 0 else None)
            a = b
    ax.set_xlabel("tempo (s)", color="#ccc"); ax.set_ylabel("x do pé no mundo (px de tela)", color="#ccc")
    ax.set_title("posição de cada pé em coordenadas de mundo: apoio (traço grosso) = reta HORIZONTAL = pé parado; balanço (fino) = pé indo à frente", color="#eee", fontsize=10)
    ax.tick_params(colors="#aaa"); [s.set_color("#444") for s in ax.spines.values()]
    ax.legend(facecolor="#1c1c26", labelcolor="#ddd", fontsize=8, ncol=4, loc="lower right")
    fig.tight_layout()
    tmp = os.path.join(out, "_grafico.png"); fig.savefig(tmp); plt.close(fig)
    g = Image.open(tmp).convert("RGB")
    img.paste(g.resize((W, int(g.height * W / g.width))), (0, y2))
    img = img.crop((0, 0, W, y2 + int(g.height * W / g.width)))
    os.remove(tmp)
    img.save(os.path.join(out, "tira_andar.png"))
    print("tira_andar.png", img.size)


def tira_voar(src, out):
    d = os.path.join(src, "gait", "voar_d_sem")
    n = len([x for x in os.listdir(d) if x.endswith(".png")])
    idx = [int(i * n / 12) for i in range(12)]
    box = (30, 40, 610, 620)
    S = 0.5
    cw, ch = int((box[2] - box[0]) * S), int((box[3] - box[1]) * S)
    cols = 4
    f = fonte(14)
    img = Image.new("RGB", (cw * cols, (ch + 4) * 3 + 30), (16, 16, 22))
    dr = ImageDraw.Draw(img)
    dr.text((8, 6), "VOAR (ciclo de 3,6 s, 12 de 108 quadros): 2 batidas (descida rápida, subida lenta com a asa encurtada) + planeio · linha amarela = chão", fill=(230, 230, 240), font=f)
    for c, i in enumerate(idx):
        im = Image.open(os.path.join(d, "%03d.png" % i)).convert("RGB")
        cell = im.crop(box).resize((cw, ch), Image.LANCZOS)
        d2 = ImageDraw.Draw(cell)
        gy = (GROUND_Y - box[1]) * S
        d2.line([(0, gy), (cw, gy)], fill=(255, 235, 120), width=1)
        d2.text((6, 4), "t=%.2f s" % (i / 30.0), fill=(255, 255, 255), font=f)
        img.paste(cell, ((c % cols) * cw, 28 + (c // cols) * (ch + 4)))
    img.save(os.path.join(out, "tira_voar.png"))
    print("tira_voar.png", img.size)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="/tmp/piloto_av2")
    ap.add_argument("--out", default="/mnt/project-files/mascotes-previas/piloto_negro_andar_voar")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    tira_andar(a.src, a.out)
    tira_voar(a.src, a.out)
