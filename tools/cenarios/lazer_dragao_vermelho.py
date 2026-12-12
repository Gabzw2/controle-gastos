#!/usr/bin/env python3
"""Lazer do Dragão Vermelho: ARENA DE BATALHA em vermelho e dourado.

Areia com círculo dourado, arquibancadas com a multidão em silhueta pulando e balançando (torcida comemora em
momentos do loop), portão do dragão com grade que sobe (evento) e olhos brilhando na escuridão, estátua dourada de
dragão cuspindo fogo, colunas com braseiros, estandartes vermelhos e dourados, gongo que é batido (evento, com onda
sonora), fogos de artifício dourados e vermelhos (eventos), boneco de treino que balança ao ser atingido, confete,
brasas subindo, sol/lua conforme o período, lanças e escudos, troféu.

  /tmp/bvenv/bin/python tools/cenarios/lazer_dragao_vermelho.py -o /tmp/cenarios/lazer_dragao_vermelho.glb
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
import _dragao_comum as dc  # noqa: E402

PALETA = {
    "areia": tons("E6BD72", 0.14, 0.28, 0.18),
    "areia2": tons("C99A55", 0.16, 0.30, 0.10),
    "pedra": tons("C2B293", 0.16, 0.30, 0.22),
    "pedra_esc": tons("8F7E68", 0.18, 0.34, 0.14),
    "vermelho": tons("CC342C", 0.20, 0.38, 0.26),
    "verm_esc": tons("8E1F25", 0.20, 0.38, 0.18),
    "ouro": tons("F7BF3C", 0.20, 0.38, 0.38),
    "madeira": tons("80502E", 0.20, 0.38, 0.18),
    "ferro": tons("626072", 0.20, 0.38, 0.35),
    "vao": tons("2E1F2B", 0.20, 0.36, 0.0),
    "tc1": tons("74303C", 0.18, 0.34, 0.0),
    "tc2": tons("CF8F2B", 0.18, 0.34, 0.0),
    "tc3": tons("403E52", 0.18, 0.34, 0.0),
    "tc4": tons("DDD6C2", 0.18, 0.34, 0.0),
    "pele": tons("E0A878", 0.18, 0.34, 0.10),
    "palha": tons("DDBF5E", 0.18, 0.34, 0.15),
    "ceu_dia": plano("86CBF0"),
    "ceu_tarde": plano("F27C48"),
    "ceu_noite": plano("1A1642"),
    "sol_dia": plano("FFE680"),
    "sol_tarde": plano("FFB040"),
    "lua": plano("FFF3C8"),
    "chama_ext": plano("FF5A1A"),
    "chama_int": plano("FFD96A"),
    "fogo_ouro": plano("FFD54A"),
    "fogo_verm": plano("FF4A3A"),
    "onda_luz": plano("FFF1B0"),
    "olho_luz": plano("FFC21A"),
    "nuvem": plano("FFFFFF"),
}

ZW = -2.35   # face da muralha da arena


def construir(c: Cena):
    rnd = random.Random(44)
    c.grupo("fundo")
    c.grupo("chao_g")
    # ------------------------------------------------ céu, sol/lua, nuvens
    dc.ceus(c, {"dia": "ceu_dia", "tarde": "ceu_tarde", "noite": "ceu_noite"})
    sx, sy = 2.6, 3.1
    g = c.grupo("sol_dia", pivo=(sx, sy, -7.2), pai="ceu_dia")
    dc.disco(c, g, sx, sy, -7.2, 0.5, "sol_dia", segs=18)
    for k in range(12):  # raios
        a = k * math.pi / 6
        c.peca(g, c.poligonos([[(sx + 0.62 * math.cos(a - 0.09), sy + 0.62 * math.sin(a - 0.09), -7.2),
                                (sx + 0.62 * math.cos(a + 0.09), sy + 0.62 * math.sin(a + 0.09), -7.2),
                                (sx + 0.95 * math.cos(a), sy + 0.95 * math.sin(a), -7.2)]], "sol_dia"), 0, luz=True)
    c.girar(g, "z", 1)
    dc.disco(c, "ceu_tarde", -1.2, 2.1, -7.2, 0.85, "sol_tarde", segs=20)
    dc.disco(c, "ceu_noite", 2.3, 3.2, -7.2, 0.55, "lua", segs=18)
    for dx, dy, rr in ((-0.15, 0.12, 0.12), (0.18, -0.12, 0.09)):
        dc.disco(c, "ceu_noite", 2.3 + dx, 3.2 + dy, -7.15, rr, "ceu_noite", segs=8)
    dc.estrelas(c, "estrela", "noite", 4, "lua", -4.0, 4.0, 2.6, 4.0, -7.1, seed=14, tam=0.06)
    for k, (x, y, e) in enumerate(((-2.6, 3.2, 1.2), (0.6, 3.5, 1.5))):
        g = c.grupo(f"nuvem{k}", pivo=(x, y, -7.0), pai="ceu_dia")
        bolas = [c.esfera((x + dx * e, y + dy * e, -7.0), r * e, "nuvem", segs=8, aneis=5, escala=(1, 0.6, 0.2))
                 for dx, dy, r in ((0, 0, 0.36), (0.4, 0.03, 0.28), (-0.4, 0.0, 0.28))]
        c.peca(g, c.juntar_obs(bolas), 0, luz=True)
        c.oscilar(g, "pos", "x", 1.0 + 0.4 * k, ciclos=1, fase=k * 0.4)

    # fogos de artifício (eventos)
    def fogo(nome, x, y, q0, lin1, lin2):
        g = c.grupo(nome, pivo=(x, y, -6.9))
        for k in range(12):
            a = k * math.pi / 6
            l = 0.55 if k % 2 == 0 else 0.38
            c.peca(g, c.poligonos([[(x + 0.12 * math.cos(a - 0.07), y + 0.12 * math.sin(a - 0.07), -6.9),
                                    (x + 0.12 * math.cos(a + 0.07), y + 0.12 * math.sin(a + 0.07), -6.9),
                                    (x + l * math.cos(a), y + l * math.sin(a), -6.9)]], lin1 if k % 2 == 0 else lin2), 0, luz=True)
            c.peca(g, c.esfera((x + (l + 0.1) * math.cos(a), y + (l + 0.1) * math.sin(a), -6.9), 0.035, lin2 if k % 2 == 0 else lin1,
                               segs=4, aneis=3), 0, luz=True)
        tr = [(0, 0.001), (q0 - 1, 0.001)] + [(q0 + 2 * i, 0.15 + 0.85 * (i / 8) ** 0.6) for i in range(0, 9)] + \
             [(q0 + 22, 1.15), (q0 + 24, 0.001), (LOOP, 0.001)]
        c.chaves(g, "esc", "xyz", tr, interp="LINEAR")
    fogo("fogos_a", -2.0, 3.0, 40, "fogo_ouro", "fogo_verm")
    fogo("fogos_b", 1.0, 3.35, 112, "fogo_verm", "fogo_ouro")
    fogo("fogos_c", -0.2, 2.75, 186, "fogo_ouro", "onda_luz")

    # ------------------------------------------------ chão: areia, aro de pedra, círculo dourado
    c.peca("chao_g", c.caixa((0, -0.5, -3), (28, 1.0, 10.2), "areia"), 0, plano=True)
    for k in range(34):  # ondulações e marcas na areia
        x, z = rnd.uniform(-4.5, 4.5), rnd.uniform(-2.2, 2.0)
        if abs(x) < 0.7 and -0.6 < z < 0.8:
            continue
        pts = [(x + 0.18 * i, 0.004, z + 0.04 * math.sin(i * 2.2 + k)) for i in range(4)]
        c.peca("chao_g", c.tinta(pts, 0.012, normal=(0, 1, 0), linha="areia2"), 0)
    c.peca("chao_g", c.toro((0, 0.01, 0.15), 1.30, 0.030, "ouro", segs=36, segs_tubo=3), 0, luz=False)
    c.peca("chao_g", c.toro((0, 0.01, 0.15), 1.12, 0.018, "vermelho", segs=36, segs_tubo=3), 0)
    for k in range(16):  # raios do sol da arena
        a = math.radians(k * 22.5)
        c.peca("chao_g", c.tinta([(1.34 * math.cos(a), 0.012, 0.15 + 1.34 * math.sin(a)),
                                  ((1.5 if k % 2 else 1.7) * math.cos(a), 0.012, 0.15 + (1.5 if k % 2 else 1.7) * math.sin(a))],
                                 0.03 if k % 2 == 0 else 0.018, normal=(0, 1, 0), linha="vermelho"), 0)
    estrela = [(1.02 * math.sin(math.radians(k * 144 + 36)), 0.012, 0.15 - 1.02 * math.cos(math.radians(k * 144 + 36)))
               for k in range(5)]
    c.peca("chao_g", c.tinta(estrela, 0.014, normal=(0, 1, 0), linha="areia2", fechado=True), 0)
    for k in range(14):  # pedrinhas
        x = rnd.choice((-1, 1)) * rnd.uniform(1.0, 4.4)
        z = rnd.uniform(-2.0, 1.9)
        s_ = rnd.uniform(0.05, 0.12)
        c.peca("chao_g", c.caixa((x, s_ / 2 - 0.005, z), (s_ * 1.4, s_, s_), "pedra_esc", rot=(0, rnd.uniform(0, 90), 0)), 0.005,
               plano=True)

    # ------------------------------------------------ muralha da arena + arquibancadas + torcida
    c.peca("fundo", c.caixa((0, 0.34, -2.62), (11.6, 0.68, 0.5), "pedra"), 0.008, plano=True)
    c.peca("fundo", c.caixa((0, 0.05, ZW + 0.03), (11.6, 0.10, 0.08), "pedra_esc"), 0.005, plano=True)
    c.peca("fundo", c.caixa((0, 0.55, ZW + 0.02), (11.6, 0.16, 0.04), "vermelho"), 0, plano=True)
    c.peca("fundo", c.caixa((0, 0.66, ZW + 0.03), (11.6, 0.04, 0.06), "ouro"), 0.003, plano=True)
    for k in range(-14, 15):  # arcos escuros na mureta
        x = k * 0.4
        if abs(x) > 1.45 and k % 3 == 0:
            c.peca("fundo", c.caixa((x, 0.22, ZW + 0.005), (0.22, 0.30, 0.01), "vao"), 0)
            c.peca("fundo", c.cilindro((x, 0.37, ZW + 0.005), 0.01, 0.11, "vao", segs=8, eixo="z"), 0)
    tiers = [(0.95, -3.0), (1.25, -3.5), (1.55, -4.0)]
    for t, (h, z) in enumerate(tiers):
        c.peca("fundo", c.caixa((0, h / 2, z - 0.05), (12.6, h, 0.52), "pedra" if t % 2 == 0 else "pedra_esc"), 0.006, plano=True)
        c.peca("fundo", c.caixa((0, h - 0.02, z + 0.215), (12.6, 0.05, 0.06), "ouro" if t == 1 else "vermelho"), 0, plano=True)
        for k in range(-6, 7):
            c.peca("fundo", c.tinta([(k * 1.0, 0.06, z + 0.222), (k * 1.0, h - 0.05, z + 0.222)], 0.010), 0)
    c.peca("fundo", c.caixa((0, 1.15, -4.62), (13.0, 2.3, 0.4), "pedra_esc"), 0.008, plano=True)
    for k in range(-6, 7):  # arcadas da parede alta
        x = k * 0.9
        c.peca("fundo", c.caixa((x, 1.75, -4.40), (0.42, 0.5, 0.02), "vao"), 0)
        c.peca("fundo", c.cilindro((x, 2.0, -4.40), 0.02, 0.21, "vao", segs=8, eixo="z"), 0)
        c.peca("fundo", c.caixa((x, 2.28, -4.40), (0.88, 0.06, 0.04), "ouro"), 0)
    gl = c.grupo("arcadas_luz", periodo="noite")
    for k in range(-6, 7):
        c.peca(gl, c.caixa((k * 0.9, 1.72, -4.385), (0.18, 0.30, 0.01), "chama_int"), 0, luz=True)
        c.peca(gl, c.cilindro((k * 0.9, 1.87, -4.385), 0.01, 0.09, "chama_int", segs=6, eixo="z"), 0, luz=True)
    for k in range(-14, 15):  # ameias
        c.peca("fundo", c.caixa((k * 0.46, 2.45, -4.62), (0.26, 0.22, 0.3), "pedra"), 0.005, plano=True)
    # multidão (3 fileiras = 3 grupos animados)
    cores = ["tc1", "tc2", "tc3", "tc4", "vermelho"]
    for ti, (h, z) in enumerate(tiers):
        g = c.grupo(f"torcida{ti}", pivo=(0, h, z))
        figs = []
        x = -4.7 + 0.12 * ti
        while x < 4.8:
            if rnd.random() < 0.88:
                lin = rnd.choice(cores)
                figs.append(c.cilindro((x, h, z), 0.19, 0.075, lin, r_topo=0.05, segs=4, tampa=False))
                figs.append(c.esfera((x, h + 0.25, z), 0.065, "pele" if rnd.random() < 0.6 else lin, segs=5, aneis=3))
                if rnd.random() < 0.45:  # braços para cima
                    for s in (-1, 1):
                        figs.append(c.cilindro((x + 0.05 * s, h + 0.14, z), 0.17, 0.016, "pele", segs=3, tampa=False,
                                               eixo=(0.45 * s, 1, 0.0)))
            x += rnd.uniform(0.30, 0.42)
        c.peca(g, c.juntar_obs(figs), 0)
        ev = [(0, 0.0)]
        a0, a1 = (14 + 40 * ti, 120 + 20 * ti)
        for q in range(8, LOOP + 1, 8):
            v = 0.012 * math.sin(2 * math.pi * (3 * q / LOOP + ti * 0.3))
            for (b0, b1) in ((a0, a0 + 36), (a1, a1 + 36)):  # torcida pula (eventos)
                if b0 <= q <= b1:
                    v += 0.05 * abs(math.sin((q - b0) / 36 * 3 * math.pi)) * (1 if (q - b0) < 34 else 0)
            ev.append((q, v))
        ev[-1] = (LOOP, 0.0)
        c.chaves(g, "pos", "y", ev, interp="LINEAR")

    # ------------------------------------------------ portão do dragão com grade (portcullis)
    c.peca("fundo", c.caixa((0, 0.95, -2.62), (2.5, 1.9, 0.5), "pedra"), 0.009, plano=True)
    c.peca("fundo", c.caixa((0, 1.52, ZW - 0.0), (2.54, 0.08, 0.06), "ouro"), 0.004, plano=True)
    for row in range(5):
        y = 0.2 + row * 0.33
        for x0, x1 in ((-1.22, -0.62), (0.62, 1.22)):
            c.peca("fundo", c.tinta([(x0, y, ZW + 0.003), (x1, y, ZW + 0.003)], 0.010), 0)
    AY = 0.85
    c.peca("fundo", c.caixa((0, AY / 2, ZW + 0.003), (0.96, AY, 0.01), "vao"), 0)
    c.peca("fundo", c.cilindro((0, AY, ZW + 0.003), 0.01, 0.48, "vao", segs=14, eixo="z"), 0)
    c.peca("fundo", c.toro((0, AY, ZW + 0.05), 0.54, 0.04, "ouro", segs=14, segs_tubo=4, rot=(90, 0, 0)), 0.005)
    for sgn in (-1, 1):
        c.peca("fundo", c.caixa((0.54 * sgn, AY / 2, ZW + 0.05), (0.08, AY, 0.08), "ouro"), 0.005, plano=True)
    # olhos no escuro (evento: aparecem quando a grade sobe)
    g = c.grupo("portao_olhos", pivo=(0, 0.6, ZW + 0.02))
    for sgn in (-1, 1):
        c.peca(g, c.extrudar([(0.07 * sgn, 0.60), (0.20 * sgn, 0.67), (0.18 * sgn, 0.57)], 0.01, "olho_luz",
                             origem=(0, 0, ZW + 0.02)), 0, luz=True)
    c.piscar(g, [(112, 150)])
    g = c.grupo("grade", pivo=(0, AY + 0.42, ZW + 0.03))
    for k in range(-4, 5):
        c.peca(g, c.cilindro((k * 0.1, -0.02, ZW + 0.03), AY + 0.45, 0.012, "ferro", segs=4), 0.003)
    for y in (0.12, 0.32, 0.52, 0.72, 0.92):
        c.peca(g, c.caixa((0, y, ZW + 0.03), (0.92, 0.025, 0.025), "ferro"), 0.003)
    for k in range(-4, 5):
        c.peca(g, c.cilindro((k * 0.1, -0.06, ZW + 0.03), 0.06, 0.016, "ferro", r_topo=0.0, segs=4), 0)
    c.chaves(g, "esc", "y", [(0, 1), (90, 1), (112, 0.04), (150, 0.04), (176, 1), (LOOP, 1)])
    # estandartes e escudos na casa do portão
    def emb2(g_, cx, cy, zf):
        c.peca(g_, c.cilindro((cx, cy, zf), 0.015, 0.085, "ouro", segs=8, eixo="z"), 0)
        c.peca(g_, c.extrudar([(cx - 0.04, cy - 0.03), (cx, cy + 0.05), (cx + 0.04, cy - 0.03)], 0.01, "verm_esc",
                              origem=(0, 0, zf + 0.012)), 0)
    dc.bandeira(c, "estandarte_p0", -0.92, 1.62, ZW + 0.05, 0.28, 0.7, "vermelho", "ouro", emb2, fase=0.1, dir_=1)
    dc.bandeira(c, "estandarte_p1", 0.92, 1.62, ZW + 0.05, 0.28, 0.7, "vermelho", "ouro", emb2, fase=0.6, dir_=-1)
    # busto dourado de dragão sobre o portão, com fogo na testa
    hy, hz = 2.20, -2.40
    c.peca("fundo", c.caixa((0, 1.93, -2.62), (1.0, 0.10, 0.4), "pedra_esc"), 0.006, plano=True)
    cr = [(0, -0.22), (0.15, -0.15), (0.21, 0.02), (0.13, 0.16), (0, 0.20), (-0.13, 0.16), (-0.21, 0.02), (-0.15, -0.15)]
    c.peca("fundo", c.extrudar([(a_, b_ + hy) for a_, b_ in cr], 0.12, "ouro", origem=(0, 0, hz)), 0.008)
    c.peca("fundo", c.caixa((0, hy - 0.17, hz + 0.08), (0.20, 0.12, 0.09), "ouro"), 0.006, plano=True)   # focinho
    for sgn in (-1, 1):
        c.peca("fundo", c.cilindro((0.10 * sgn, hy + 0.12, hz), 0.24, 0.045, "ouro", r_topo=0.004, segs=5,
                                   eixo=(0.55 * sgn, 1, 0)), 0.005)                                     # chifres
        c.peca("fundo", c.extrudar([(0.19 * sgn, hy + 0.0), (0.40 * sgn, hy + 0.10), (0.30 * sgn, hy - 0.10)], 0.04, "ouro",
                                   origem=(0, 0, hz - 0.01)), 0.004)                                    # orelhas
        c.peca("fundo", c.extrudar([(0.07 * sgn, hy + 0.03), (0.16 * sgn, hy + 0.09), (0.15 * sgn, hy + 0.0)], 0.01, "olho_luz",
                                   origem=(0, 0, hz + 0.065)), 0, luz=True)
        c.peca("fundo", c.esfera((0.05 * sgn, hy - 0.17, hz + 0.135), 0.016, "vao", segs=5, aneis=3), 0)  # narinas
        for t_ in (0, 1):
            c.peca("fundo", c.extrudar([(0.04 * sgn + t_ * 0.05 * sgn, hy - 0.25), (0.06 * sgn + t_ * 0.05 * sgn, hy - 0.25),
                                        (0.05 * sgn + t_ * 0.05 * sgn, hy - 0.30)], 0.01, "pedra", origem=(0, 0, hz + 0.1)), 0)
    dc.chama(c, "dragao_fogo", 0.0, hy + 0.2, hz + 0.02, "chama_ext", "chama_int", alt=0.26, r=0.07, fase=0.15)

    # ------------------------------------------------ colunas com braseiros no topo
    for k, sgn in enumerate((-1, 1)):
        x, z = sgn * 1.65, -1.75
        dc.pilar(c, "fundo", x, z, 1.95, 0.15, "pedra", "pedra_esc")
        c.peca("fundo", c.cilindro((x, 1.99, z), 0.12, 0.17, "ferro", r_topo=0.26, segs=10), 0.007)
        c.peca("fundo", c.toro((x, 2.11, z), 0.26, 0.03, "ouro", segs=10, segs_tubo=4), 0.005)
        c.peca("fundo", c.cilindro((x, 2.08, z), 0.03, 0.22, "verm_esc", segs=10), 0)
        dc.chama(c, f"coluna_fogo{k}", x, 2.11, z, "chama_ext", "chama_int", alt=0.46, r=0.16, fase=0.3 * k)
        gg = f"coluna_fogo{k}"
        for dx, dz, hh in ((0.10, 0.03, 0.32), (-0.09, -0.05, 0.28)):
            c.peca(gg, c.cilindro((x + dx, 2.11, z + dz), hh, 0.08, "chama_ext", r_topo=0.004, segs=6, eixo=(dx * 1.5, 1, dz)), 0,
                   luz=True)
        dc.brasas(c, f"brasa_c{k}_", 2, x - 0.12, x + 0.12, 2.5, 1.0, z - 0.1, z + 0.1, "chama_ext", seed=70 + k, tam=0.028,
                  lin2="chama_int")
        # estandarte pendurado na coluna
        def emb(g_, cx, cy, zf):
            c.peca(g_, c.cilindro((cx, cy, zf), 0.015, 0.075, "ouro", segs=8, eixo="z"), 0)
            c.peca(g_, c.extrudar([(cx - 0.035, cy - 0.025), (cx, cy + 0.045), (cx + 0.035, cy - 0.025)], 0.01, "verm_esc",
                                  origem=(0, 0, zf + 0.012)), 0)
        dc.bandeira(c, f"estandarte{k}", x + sgn * 0.52, 1.85, z + 0.05, 0.30, 0.95, "vermelho", "ouro", emb, fase=0.3 * k,
                    dir_=sgn)
    # varal de bandeirolas entre as colunas (âncora do teto)
    c.peca("fundo", c.tubo([(-1.65, 2.42, -1.75), (-0.8, 2.30, -1.75), (0.0, 2.26, -1.75), (0.8, 2.30, -1.75), (1.65, 2.42, -1.75)],
                           0.010, segs=5, linhas="ferro"), 0.004)
    for k in range(9):
        x = -1.45 + k * 0.36
        yy = 2.36 - 0.10 * math.sin((x + 1.65) / 3.3 * math.pi)
        c.peca("fundo", c.poligonos([[(x - 0.08, yy, -1.73), (x + 0.08, yy, -1.73), (x, yy - 0.2, -1.73)]],
                                    "vermelho" if k % 2 else "ouro"), 0, plano=True)

    # ------------------------------------------------ gongo (bate: evento) com onda sonora
    gx0, gz = 2.15, -0.75
    for sgn in (-1, 1):
        c.peca("fundo", c.cilindro((gx0 + 0.55 * sgn, 0.0, gz), 1.35, 0.045, "madeira", segs=6), 0.007)
        c.peca("fundo", c.caixa((gx0 + 0.55 * sgn, 0.04, gz), (0.18, 0.08, 0.5), "madeira"), 0.005, plano=True)
    c.peca("fundo", c.caixa((gx0, 1.33, gz), (1.28, 0.09, 0.09), "madeira"), 0.006, plano=True)
    for sgn in (-1, 1):
        c.peca("fundo", c.esfera((gx0 + 0.66 * sgn, 1.33, gz), 0.06, "ouro", segs=8, aneis=5), 0.004)
    g = c.grupo("gongo", pivo=(gx0, 1.3, gz))
    c.peca(g, c.cilindro((gx0, 0.55, gz - 0.02), 0.04, 0.40, "ouro", segs=18, eixo="z"), 0.008)
    c.peca(g, c.toro((gx0, 0.55, gz + 0.025), 0.30, 0.018, "verm_esc", segs=16, segs_tubo=3, rot=(90, 0, 0)), 0)
    c.peca(g, c.toro((gx0, 0.55, gz + 0.025), 0.17, 0.014, "verm_esc", segs=14, segs_tubo=3, rot=(90, 0, 0)), 0)
    c.peca(g, c.esfera((gx0, 0.55, gz + 0.03), 0.07, "ouro", segs=8, aneis=5, escala=(1, 1, 0.6)), 0.004)
    for sgn in (-1, 1):
        c.peca(g, c.tubo([(gx0 + 0.36 * sgn, 0.80, gz), (gx0 + 0.45 * sgn, 1.1, gz), (gx0 + 0.46 * sgn, 1.3, gz)], 0.008, segs=4,
                         linhas="madeira"), 0)
    tr = [(0, 0.0)]
    for q in range(2, LOOP + 1, 2):
        v = 0.0
        for q0 in (38, 148):
            if q >= q0:
                v += 5.0 * math.exp(-(q - q0) / 14.0) * math.sin((q - q0) * 1.2)
        tr.append((q, v))
    tr[-1] = (LOOP, tr[-1][1] * 0.0)
    c.chaves(g, "rot", "x", tr, interp="LINEAR")
    g = c.grupo("gongo_maleta", pivo=(gx0, 1.5, gz + 0.62))
    c.peca(g, c.tubo([(gx0, 1.5, gz + 0.62), (gx0, 1.2, gz + 0.62), (gx0, 0.92, gz + 0.62)], 0.014, segs=5, linhas="madeira"), 0.004)
    c.peca(g, c.esfera((gx0, 0.88, gz + 0.62), 0.085, "vermelho", segs=8, aneis=5), 0.005)
    c.peca("fundo", c.cilindro((gx0 - 0.04, 1.36, gz + 0.62), 0.08, 0.02, "ferro", segs=5, eixo="x"), 0.003)
    mk = [(0, 18)]
    for q0 in (38, 148):
        mk += [(q0 - 18, 18), (q0 - 6, 48), (q0 - 1, -52), (q0 + 8, 6), (q0 + 22, 18)]
    mk.append((LOOP, 18))
    mk = sorted(set(mk))
    c.chaves(g, "rot", "x", mk)
    g = c.grupo("gongo_onda", pivo=(gx0, 0.55, gz + 0.1))
    c.peca(g, c.toro((gx0, 0.55, gz + 0.1), 0.42, 0.018, "onda_luz", segs=18, segs_tubo=3, rot=(90, 0, 0)), 0, luz=True)
    es = [(0, 0.001)]
    for q0 in (38, 148):
        es += [(q0 - 1, 0.001)] + [(q0 + 3 * i, 0.5 + 0.35 * i) for i in range(0, 9)] + [(q0 + 26, 0.001)]
    es.append((LOOP, 0.001))
    c.chaves(g, "esc", "xyz", sorted(set(es)), interp="LINEAR")

    # ------------------------------------------------ boneco de treino (balança quando atingido)
    bx, bz = -2.6, -0.8
    c.peca("fundo", c.cilindro((bx, 0.0, bz), 0.04, 0.22, "madeira", segs=8), 0.005)
    g = c.grupo("boneco", pivo=(bx, 0.04, bz))
    c.peca(g, c.cilindro((bx, 0.04, bz), 0.95, 0.045, "madeira", segs=6), 0.006)
    c.peca(g, c.caixa((bx, 0.72, bz), (0.55, 0.06, 0.06), "madeira"), 0.005)
    c.peca(g, c.esfera((bx, 0.62, bz), 0.12, "palha", segs=8, aneis=5, escala=(1, 1.3, 0.8)), 0.006)
    c.peca(g, c.esfera((bx, 1.07, bz), 0.10, "palha", segs=8, aneis=5), 0.006)
    c.peca(g, c.cilindro((bx, 1.12, bz), 0.04, 0.12, "vermelho", r_topo=0.07, segs=8), 0.004)
    for sgn in (-1, 1):
        c.peca(g, c.esfera((bx + 0.28 * sgn, 0.72, bz), 0.055, "palha", segs=6, aneis=4), 0.004)
    c.peca(g, c.cilindro((bx - 0.25, 0.68, bz + 0.06), 0.03, 0.16, "ferro", segs=10, eixo="z"), 0.005)
    c.peca(g, c.cilindro((bx - 0.25, 0.68, bz + 0.09), 0.02, 0.11, "vermelho", segs=10, eixo="z"), 0)
    wob = [(0, 0)]
    for q in range(2, LOOP + 1, 2):
        v = 0.0
        for q0 in (92, 200):
            if q >= q0:
                v += 11.0 * math.exp(-(q - q0) / 16.0) * math.sin((q - q0) * 0.7)
        wob.append((q, v))
    wob[-1] = (LOOP, 0.0)
    c.chaves(g, "rot", "z", wob, interp="LINEAR")

    # ------------------------------------------------ lanças e escudos, troféu, estandarte de chão
    for sgn, x0 in ((-1, -3.5), (1, 3.4)):
        for k in range(3):
            x = x0 + sgn * 0.0 + 0.30 * k * (1 if sgn > 0 else -1) * 0.0 + 0.28 * k * sgn
            c.peca("fundo", c.cilindro((x, 0.0, -2.0), 1.35 + 0.1 * (k % 2), 0.018, "madeira", segs=4), 0.004)
            c.peca("fundo", c.cilindro((x, 1.35 + 0.1 * (k % 2), -2.0), 0.18, 0.04, "ferro", r_topo=0.0, segs=4), 0.004)
            c.peca("fundo", c.caixa((x, 1.3 + 0.1 * (k % 2), -2.0), (0.10, 0.05, 0.02), "vermelho"), 0)
        c.peca("fundo", c.caixa((x0 + sgn * 0.28, 0.12, -2.0), (1.1, 0.04, 0.12), "madeira"), 0.004)
        c.peca("fundo", c.cilindro((x0 + sgn * 0.28, 0.55, -1.8), 0.05, 0.22, "ouro", segs=12, eixo="z"), 0.006)
        c.peca("fundo", c.cilindro((x0 + sgn * 0.28, 0.55, -1.75), 0.02, 0.16, "vermelho", segs=12, eixo="z"), 0)
        c.peca("fundo", c.esfera((x0 + sgn * 0.28, 0.55, -1.72), 0.045, "ouro", segs=8, aneis=5), 0.003)
    tx_, tz_ = -1.85, -0.85     # troféu em pedestal (mesa)
    c.peca("fundo", c.caixa((tx_, 0.22, tz_), (0.36, 0.44, 0.36), "pedra"), 0.008, plano=True)
    c.peca("fundo", c.caixa((tx_, 0.46, tz_), (0.44, 0.05, 0.44), "pedra_esc"), 0.006, plano=True)
    c.peca("fundo", c.cilindro((tx_, 0.485, tz_), 0.04, 0.09, "ouro", segs=10), 0.004)
    c.peca("fundo", c.cilindro((tx_, 0.525, tz_), 0.18, 0.03, "ouro", r_topo=0.07, segs=10), 0.004)
    taca = c.cilindro((tx_, 0.69, tz_), 0.12, 0.05, "ouro", r_topo=0.11, segs=12, tampa=False)
    c.peca("fundo", c.solidify(taca, 0.012), 0.005)
    for sgn in (-1, 1):
        c.peca("fundo", c.toro((tx_ + 0.115 * sgn, 0.74, tz_), 0.045, 0.012, "ouro", segs=8, segs_tubo=3, rot=(90, 0, 0)), 0.003)

    # ------------------------------------------------ confete e braseiros de chão
    dc.chuva(c, "confete_o", None, 14, -3.3, 3.3, -3.2, -0.9, 0.0, 3.6, "fogo_ouro", k=3, seed=21, comp=0.055, larg=0.03)
    dc.chuva(c, "confete_v", None, 14, -3.3, 3.3, -3.2, -0.9, 0.0, 3.6, "fogo_verm", k=4, seed=22, comp=0.055, larg=0.03)
    for k, sgn in enumerate((-1, 1)):
        x, z = sgn * 1.1, -1.15
        c.peca("fundo", c.cilindro((x, 0.0, z), 0.24, 0.07, "pedra", r_topo=0.06, segs=8), 0.006)
        c.peca("fundo", c.cilindro((x, 0.24, z), 0.12, 0.11, "ferro", r_topo=0.16, segs=8), 0.006)
        c.peca("fundo", c.toro((x, 0.36, z), 0.16, 0.02, "ouro", segs=8, segs_tubo=4), 0.004)
        dc.chama(c, f"braseiro{k}", x, 0.36, z, "chama_ext", "chama_int", alt=0.30, r=0.11, fase=0.5 + 0.2 * k)

    # ------------------------------------------------ âncoras
    c.ancora("parede", (-2.35, 1.05, ZW + 0.04), 0.5)
    c.ancora("teto", (0.0, 2.30, -1.70), 1.65)
    c.ancora("chao_e", (-1.85, 0.0, 0.25), 0.85)
    c.ancora("chao_d", (1.85, 0.0, 0.25), 0.85)
    c.ancora("mesa", (tx_, 0.5, tz_), 0.45)
    c.ancora("porta", (0.0, 1.50, ZW + 0.1), 0.45)


def main():
    a = args_padrao("lazer_dragao_vermelho")
    c = Cena("lazer_dragao_vermelho", PALETA)
    construir(c)
    c.exportar(a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
