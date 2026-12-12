"""Peças reutilizáveis das áreas de lazer do DRAGÃO (sombrio, negro, vermelho). Só usa a API pública do kit."""
import math
import random

from kit import LOOP, lerp


def rolar(c, g, eixo, passo, k, sinal=-1):
    """Rolagem periódica sem emenda: o grupo anda `passo` por ciclo (k ciclos no loop) e volta 1 quadro antes do fim
    de cada ciclo. Vale quando o conteúdo do grupo se repete a cada `passo` no eixo (chuva, neve, brasas, esteiras)."""
    seg = LOOP / k
    tr = []
    for i in range(k):
        q0, q1 = int(round(i * seg)), int(round((i + 1) * seg))
        tr += [(q0, 0.0), (q1 - 1, sinal * passo * (q1 - 1 - q0) / (q1 - q0))]
    tr.append((LOOP, 0.0))
    c.chaves(g, "pos", eixo, tr, interp="LINEAR")


def ceus(c, cores, z=-7.5, larg=30.0, y0=-1.0, y1=11.0):
    """Um painel de céu por período: cores = {'dia': linha, 'tarde': linha, 'noite': linha}."""
    for per, lin in cores.items():
        g = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(g, c.caixa((0, (y0 + y1) / 2, z), (larg, y1 - y0, 0.1), lin), 0, luz=True)


def faixas_ceu(c, per, linhas, z=-7.4, larg=30.0, y0=1.2, alt=0.9):
    """Faixas horizontais de céu (degradê em degraus) dentro do período."""
    for i, lin in enumerate(linhas):
        c.peca(f"ceu_{per}", c.caixa((0, y0 + i * alt + alt / 2, z + 0.02 * (i + 1)), (larg, alt, 0.05), lin), 0,
               luz=True)


def disco(c, grupo, x, y, z, r, lin, luz=True, segs=28):
    c.peca(grupo, c.cilindro((x, y, z), 0.04, r, lin, eixo="z", segs=segs), 0, luz=luz)


def estrelas(c, pref, per, n, lin, x0, x1, y0, y1, z, seed=3, tam=0.05, ciclos=(1, 2, 3, 4)):
    rnd = random.Random(seed)
    for k in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        s = tam * rnd.uniform(0.6, 1.3)
        g = c.grupo(f"{pref}{k}", pivo=(x, y, z), periodo=per)
        c.peca(g, c.poligonos([[(x - s, y, z), (x, y - s * 1.3, z), (x + s, y, z), (x, y + s * 1.3, z)]], lin), 0,
               luz=True)
        c.oscilar(g, "esc", "xyz", 0.5, ciclos=ciclos[k % len(ciclos)], fase=(k * 0.17) % 1)


def chama(c, nome, x, y, z, ext, inte, alt=0.22, r=0.07, fase=0.0, periodo=None):
    """Chama de fogo (luz) que dança: cone externo + núcleo mais claro, um grupo só."""
    g = c.grupo(nome, pivo=(x, y, z), periodo=periodo)
    c.peca(g, c.cilindro((x, y, z), alt, r, ext, r_topo=0.004, segs=8), 0, luz=True)
    c.peca(g, c.cilindro((x + 0.01, y, z + 0.012), alt * 0.62, r * 0.55, inte, r_topo=0.004, segs=6), 0, luz=True)
    c.oscilar_multi(g, [("esc", "y", 0.22, 5, fase), ("esc", "x", 0.12, 4, fase + 0.3)])
    return g


def bandeira(c, nome, x, ytopo, z, larg, alt, lin, lin_borda, emblema=None, mastro="ferro", fase=0.0, dir_=1,
             pend=True):
    """Estandarte pendurado numa barra horizontal (barra + folha ondulada que balança). emblema(g, cx, cy, zf) opcional."""
    c.peca("fundo", c.cilindro((x - larg / 2 - 0.05, ytopo, z), larg + 0.10, 0.018, mastro, eixo="x", segs=6), 0.005)
    g = c.grupo(nome, pivo=(x, ytopo, z))
    zf = z + 0.02

    def onda(s, t):
        xx = x + (s - 0.5) * larg
        yy = ytopo - 0.02 - t * alt + (0.05 * (1 - s) * t if pend else 0)
        return (xx, yy, z + 0.03 * math.sin(s * 3 * math.pi + t * 2) * t)
    f = c.folha(onda, 4, 6, lin)
    c.peca(g, c.solidify(f, 0.015), 0.007)
    # ponta em V
    if pend:
        c.peca(g, c.poligonos([[(x - larg / 2, ytopo - 0.02 - alt, z + 0.02), (x, ytopo - 0.02 - alt - larg * 0.28, z + 0.02),
                                (x + larg / 2, ytopo - 0.02 - alt, z + 0.02)]], lin_borda), 0, plano=True)
    c.peca(g, c.caixa((x, ytopo - 0.05, z + 0.02), (larg, 0.06, 0.02), lin_borda), 0.004)
    if emblema:
        emblema(g, x, ytopo - alt * 0.5, z + 0.05)
    c.oscilar_multi(g, [("rot", "z", 2.5 * dir_, 2, fase), ("rot", "x", 3.0, 1, fase + 0.2), ("rot", "y", 5.0, 2, fase)])
    return g


def chuva(c, nome, per, n, x0, x1, z0, z1, ybot, ytop, lin, k=20, seed=5, comp=0.22, larg=0.008):
    """Gotas finas caindo, em fileiras periódicas (sem emenda). Cada fileira repete a cada `passo` em y."""
    rnd = random.Random(seed)
    passo = (ytop - ybot) / 4.0
    g = c.grupo(nome, pivo=(0, 0, 0), periodo=per)
    polis = []
    for i in range(n):
        x, z = rnd.uniform(x0, x1), rnd.uniform(z0, z1)
        y = ybot + rnd.uniform(0, passo)
        for r in range(5):
            yy = y + r * passo
            polis.append([(x - larg, yy, z), (x + larg, yy, z), (x + larg * 0.4 + 0.02, yy + comp, z),
                          (x - larg * 0.4 + 0.02, yy + comp, z)])
    c.peca(g, c.poligonos(polis, lin), 0, luz=True)
    rolar(c, g, "y", passo, k)
    return g


def brasas(c, pref, n, x0, x1, y0, alt, z0, z1, lin, per=None, seed=11, tam=0.03, lin2=None):
    """Faíscas/brasas subindo (cada uma sobe `alt`, balançando, encolhendo no fim). Fases espalhadas."""
    rnd = random.Random(seed)
    for k in range(n):
        x, z = rnd.uniform(x0, x1), rnd.uniform(z0, z1)
        s = tam * rnd.uniform(0.7, 1.4)
        g = c.grupo(f"{pref}{k}", pivo=(x, y0, z), periodo=per)
        c.peca(g, c.poligonos([[(x - s, y0, z), (x, y0 - s * 1.3, z), (x + s, y0, z), (x, y0 + s * 1.3, z)]],
                              lin if (lin2 is None or k % 2) else lin2), 0, luz=True)
        off = rnd.uniform(0, 1)
        ciclos = rnd.choice((1, 2))
        ty, tx, te = [], [], []
        for q in range(0, LOOP + 1, 12):
            f = ((q / LOOP) * ciclos + off) % 1.0
            ty.append((q, alt * f))
            tx.append((q, 0.12 * math.sin(f * 2 * math.pi * 1.5 + k)))
            te.append((q, max(0.03, math.sin(math.pi * f))))
        c.chaves_multi(g, {("pos", "y"): ty, ("pos", "x"): tx, ("esc", "xyz"): te}, interp="LINEAR")


def nevoa(c, pref, n, lin, x0, x1, z0, z1, y, tam, per=None, seed=2, deriva=0.5, luz=False):
    rnd = random.Random(seed)
    for k in range(n):
        x, z = rnd.uniform(x0, x1), rnd.uniform(z0, z1)
        s = tam * rnd.uniform(0.7, 1.3)
        g = c.grupo(f"{pref}{k}", pivo=(x, y, z), periodo=per)
        bol = [c.esfera((x + dx * s, y + dy * s, z + dz * s), r * s, lin, segs=8, aneis=4, escala=(1, 0.38, 1))
               for dx, dy, dz, r in ((0, 0, 0, 0.55), (0.6, 0.02, 0.1, 0.42), (-0.6, 0.0, -0.1, 0.45))]
        c.peca(g, c.juntar_obs(bol), 0, luz=luz)
        c.oscilar_multi(g, [("pos", "x", deriva * rnd.uniform(0.6, 1.2), 1, rnd.uniform(0, 1)),
                            ("pos", "y", 0.03, 2, rnd.uniform(0, 1))])


def morcego(c, nome, cx, cy, z, rx, ry, fase, lin, lin_asa=None, esc=1.0, per=None, ciclos=1):
    """Morcego voando numa órbita em 8 (corpo percorre o caminho; as duas asas batem em grupos filhos)."""
    lin_asa = lin_asa or lin
    px, py = cx + rx * math.cos(2 * math.pi * fase), cy + ry * math.sin(4 * math.pi * fase)
    g = c.grupo(nome, pivo=(px, py, z), periodo=per)
    s = esc
    c.peca(g, c.esfera((px, py, z), 0.05 * s, lin, segs=8, aneis=5, escala=(0.8, 1.0, 1.2)), 0.004)
    tx, ty = [], []
    for q in range(0, LOOP + 1, 8):
        a = 2 * math.pi * (ciclos * q / LOOP + fase)
        tx.append((q, cx + rx * math.cos(a) - px))
        ty.append((q, cy + ry * math.sin(2 * a) - py))
    c.chaves_multi(g, {("pos", "x"): tx, ("pos", "y"): ty}, interp="LINEAR")
    ga = c.grupo(f"{nome}_asas", pivo=(px, py, z), pai=nome, periodo=per)
    for lado in (-1, 1):
        pts = [(lado * x * s, y * s) for x, y in ((0, 0.02), (0.16, 0.07), (0.12, -0.01), (0.07, 0.01), (0.04, -0.03))]
        c.peca(ga, c.extrudar(pts, 0.008, lin_asa, origem=(px + lado * 0.03 * s, py, z)), 0.003)
    c.oscilar(ga, "esc", "y", 0.55, ciclos=10 * ciclos)


def pilar(c, g, x, z, h, r, lin, lin_base=None, quebrado=0.0, segs=8):
    """Coluna com base e capitel (quebrado>0 corta o topo a essa fração de altura e põe um toco irregular)."""
    lin_base = lin_base or lin
    c.peca(g, c.caixa((x, 0.06, z), (r * 3.0, 0.12, r * 3.0), lin_base), 0.008, plano=True)
    c.peca(g, c.caixa((x, 0.16, z), (r * 2.5, 0.08, r * 2.5), lin_base), 0.007, plano=True)
    hh = h * (1 - quebrado)
    c.peca(g, c.cilindro((x, 0.2, z), hh - 0.2, r, lin, r_topo=r * 0.9, segs=segs), 0.008)
    if quebrado == 0:
        c.peca(g, c.caixa((x, h + 0.04, z), (r * 2.8, 0.08, r * 2.8), lin_base), 0.008, plano=True)
        c.peca(g, c.caixa((x, h - 0.04, z), (r * 2.3, 0.08, r * 2.3), lin_base), 0.007, plano=True)
    else:
        c.peca(g, c.cilindro((x, hh, z), 0.10, r * 0.9, lin, r_topo=r * 0.3, segs=segs), 0.007)


def cristal(c, g, x, y, z, h, r, lin, luz=False, incl=(0, 0, 0)):
    """Cristal de ponta (hexágono com topo pontudo)."""
    ob = c.cilindro((0, 0, 0), h * 0.72, r, lin, r_topo=r * 0.9, segs=6)
    ponta = c.cilindro((0, h * 0.72, 0), h * 0.28, r * 0.9, lin, r_topo=0.003, segs=6)
    j = c.juntar_obs([ob, ponta])
    c.mover(j, desloc=(x, y, z), rot=incl)
    c.peca(g, j, 0.008, luz=luz, plano=True)
    return j


def fantasma(c, nome, x, y, z, lin, lin_olho, esc=1.0):
    """Fantasminha: corpo gota + 'saia' ondulada + olhos. Retorna o grupo."""
    g = c.grupo(nome, pivo=(x, y, z))
    s = esc
    c.peca(g, c.esfera((x, y + 0.10 * s, z), 0.12 * s, lin, segs=10, aneis=6, escala=(1, 1.1, 0.9)), 0.006)
    c.peca(g, c.cilindro((x, y - 0.05 * s, z), 0.16 * s, 0.12 * s, lin, r_topo=0.115 * s, segs=10, tampa=False), 0.006)
    for k in range(3):
        a = k * math.pi * 2 / 3 + 0.4
        c.peca(g, c.esfera((x + 0.09 * s * math.cos(a), y - 0.06 * s, z + 0.07 * s * math.sin(a)), 0.035 * s, lin,
                           segs=6, aneis=4), 0.004)
    for dx in (-0.045, 0.045):
        c.peca(g, c.esfera((x + dx * s, y + 0.12 * s, z + 0.105 * s), 0.025 * s, lin_olho, segs=6, aneis=4), 0, luz=True)
    return g


def espiral_runas(c, g, cx, cy, z, r, n, lin, larg=0.05, alt=0.07, luz=True):
    """Pequenas marcas (runas) em círculo, todas no mesmo grupo (gira com ele)."""
    for k in range(n):
        a = 2 * math.pi * k / n
        px, py = cx + r * math.cos(a), cy + r * math.sin(a)
        ang = math.degrees(a) - 90
        forma = k % 4
        if forma == 0:
            ob = c.caixa((px, py, z), (larg * 0.3, alt, 0.015), lin, rot=(0, 0, ang))
        elif forma == 1:
            ob = c.poligonos([[(px - larg / 2, py - alt / 2, z), (px + larg / 2, py - alt / 2, z), (px, py + alt / 2, z)]],
                             lin)
            c.mover(ob, rot=(0, 0, ang), pivo=(px, py, z))
        elif forma == 2:
            ob = c.caixa((px, py, z), (larg, larg * 0.3, 0.015), lin, rot=(0, 0, ang))
        else:
            ob = c.esfera((px, py, z), larg * 0.35, lin, segs=6, aneis=4, escala=(1, 1, 0.3))
        c.peca(g, ob, 0, luz=luz)
