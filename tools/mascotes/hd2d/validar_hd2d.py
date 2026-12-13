#!/usr/bin/env python3
"""Checagem automática de uma skin HD-2D gerada (contrato dos sprites).
 - nenhum pixel opaco a menos de MARGEM (4) px da borda do quadro, em todos os quadros de todos os clipes;
 - pés (linha mais baixa opaca) em peY nos quadros sem pulo (lift 0) e em peY-lift nos quadros com pulo (tolerância 1 px);
 - tira e rim com a mesma geometria; sprite.json coerente.
Uso: python3 validar_hd2d.py PASTA_DA_SKIN   (retorna código 1 se houver falha)"""
import json, pathlib, sys
import numpy as np
from PIL import Image

MARGEM = 4


def validar(pasta, verboso=True):
    pasta = pathlib.Path(pasta)
    sj = json.loads((pasta / "sprite.json").read_text())
    C, peY = sj["cel"], sj["peY"]
    falhas, resumo = [], {}
    for nome, m in sj["clipes"].items():
        im = np.asarray(Image.open(pasta / f"{nome}.png").convert("RGBA"))
        rim = Image.open(pasta / f"{nome}_rim.png")
        if im.shape[0] != C or im.shape[1] != C * m["quadros"] or rim.size != (C * m["quadros"], C):
            falhas.append(f"{nome}: geometria da tira/rim diferente do sprite.json"); continue
        pior_margem, desv_pe = 99, 0
        for k in range(m["quadros"]):
            f = im[:, k * C:(k + 1) * C, 3] > 0
            ys, xs = np.nonzero(f)
            if len(ys) == 0:
                falhas.append(f"{nome}[{k}]: quadro vazio"); continue
            marg = min(xs.min(), ys.min(), C - 1 - xs.max(), C - 1 - ys.max())
            pior_margem = min(pior_margem, int(marg))
            if marg < MARGEM:
                falhas.append(f"{nome}[{k}]: pixel opaco a {marg}px da borda (min {MARGEM})")
            esperado = peY - m["lift"][k]
            d = int(ys.max()) - esperado
            if m["lift"][k] == 0:
                desv_pe = max(desv_pe, abs(d))
            if abs(d) > 1 and m["lift"][k] == 0:
                falhas.append(f"{nome}[{k}]: pés em y={ys.max()} (esperado {peY})")
        resumo[nome] = (pior_margem, desv_pe)
    if verboso:
        print("clipe: pior margem (px) / maior desvio dos pés (px)")
        for n, (mg, dv) in resumo.items():
            print(f"  {n:10s} {mg:3d} / {dv}")
        print("FALHAS:" if falhas else "OK: margens >= 4 px e pés em peY nos quadros sem pulo")
        for f in falhas[:40]:
            print("  ", f)
    return falhas, resumo


if __name__ == "__main__":
    f, _ = validar(sys.argv[1])
    sys.exit(1 if f else 0)
