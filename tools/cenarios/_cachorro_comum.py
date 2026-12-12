"""Ajudantes compartilhados pelas áreas de lazer da espécie CACHORRO (lazer_cachorro_<skin>.py)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, lerp  # noqa: E402

PER = ("dia", "tarde", "noite")


def ceu(c, faixas, z=-7.5, larg=26.0):
    """faixas: {periodo: [(linha, y0, y1), ...]} -> grupos ceu_<per> (luz, sem contorno), planos largos ao fundo."""
    for per, lst in faixas.items():
        g = c.grupo(f"ceu_{per}", periodo=per)
        for lin, y0, y1 in lst:
            c.peca(g, c.caixa((0, (y0 + y1) / 2, z), (larg, y1 - y0, 0.1), lin), 0, luz=True)


def deslizar(c, g, x_ini, x_fim, fase=0.0, voltas=1):
    """Atravessa de x_ini a x_fim (deslocamento) em LINEAR, `voltas` vezes por loop; reaparece do outro lado
    (as pontas devem estar fora do quadro). fase em 0..1."""
    per = LOOP / voltas
    f0 = fase % 1.0
    tr = [(0, lerp(x_ini, x_fim, f0))]
    k = 1
    while (k - f0) * per < LOOP - 1:
        qc = (k - f0) * per
        if qc > 1:
            tr.append((round(qc - 0.5, 2), x_fim))
            tr.append((round(qc, 2), x_ini))
        k += 1
    tr.append((LOOP, lerp(x_ini, x_fim, f0)))
    c.chaves_multi(g, {("pos", "x"): tr}, interp="LINEAR")


def piscante(c, pai, pos, s, linha, ciclos=2, fase=0.0, nome=None, amp=0.5):
    """Estrela de 4 pontas que pulsa (luz). Grupo próprio com pivô nela."""
    g = c.grupo(nome or f"estrela_{abs(hash((round(pos[0], 3), round(pos[1], 3)))) % 99999}", pivo=pos, pai=pai)
    x, y, z = pos
    c.peca(g, c.poligonos([[(x - s, y, z), (x - s * .22, y - s * .22, z), (x, y - s, z), (x + s * .22, y - s * .22, z),
                             (x + s, y, z), (x + s * .22, y + s * .22, z), (x, y + s, z), (x - s * .22, y + s * .22, z)]],
                           linha), 0, luz=True)
    c.oscilar(g, "esc", "xyz", amp, ciclos=ciclos, fase=fase)
    return g


def nuvem(c, nome, pai, y, z, esc, linha, x0=0.0, fase=0.0, span=(-10, 10), voltas=1):
    g = c.grupo(nome, pivo=(x0, y, z), pai=pai)
    bolas = []
    for dx, dy, r in ((0, 0, 0.30), (0.32, -0.05, 0.22), (-0.32, -0.06, 0.21), (0.10, 0.15, 0.22), (0.58, -0.12, 0.13)):
        bolas.append(c.esfera((x0 + dx * esc, y + dy * esc, z), r * esc, linha, segs=8, aneis=4, escala=(1, 0.8, 0.3)))
    c.peca(g, c.juntar_obs(bolas), 0, luz=True)
    deslizar(c, g, span[0] - x0, span[1] - x0, fase=fase, voltas=voltas)
    return g


def raios_sol(c, nome, pai, pos, r0, r1, n, linha, voltas=1):
    g = c.grupo(nome, pivo=pos, pai=pai)
    x, y, z = pos
    polis = []
    for k in range(n):
        a = 2 * math.pi * k / n
        w = 0.07
        pts = [(x + math.cos(a - w) * r0, y + math.sin(a - w) * r0, z), (x + math.cos(a) * r1, y + math.sin(a) * r1, z),
               (x + math.cos(a + w) * r0, y + math.sin(a + w) * r0, z)]
        polis.append(pts)
    c.peca(g, c.poligonos(polis, linha), 0, luz=True)
    c.girar(g, "z", voltas)
    return g


def fumaca(c, nome, pos, linha, n=3, alt=0.45, raio=0.04, luz=False, deriva=0.04, pai=None, periodo=None):
    """n bolinhas que sobem, crescem e somem em ciclo (fecha em 240)."""
    gs = []
    for k in range(n):
        g = c.grupo(f"{nome}{k}", pivo=pos, pai=pai, periodo=periodo)
        c.peca(g, c.esfera(pos, raio, linha, segs=8, aneis=5), 0, luz=luz)
        off = k * LOOP // n
        tr = {("pos", "y"): [], ("pos", "x"): [], ("esc", "xyz"): []}
        for q in range(0, LOOP + 1, 10):
            f = ((q + off) % LOOP) / LOOP
            tr[("pos", "y")].append((q, alt * f))
            tr[("pos", "x")].append((q, deriva * math.sin(f * 4 * math.pi)))
            tr[("esc", "xyz")].append((q, max(0.03, math.sin(math.pi * f) * 1.3)))
        c.chaves_multi(g, tr, interp="LINEAR")
        gs.append(g)
    return gs


def chama(c, nome, pos, r, h, l1, l2, ciclos=6, fase=0.0, pai=None, periodo=None):
    """Chama de duas camadas (luz) que tremula."""
    x, y, z = pos
    g = c.grupo(nome, pivo=(x, y, z), pai=pai, periodo=periodo)
    c.peca(g, c.cilindro((x, y, z), h, r, l1, r_topo=0.0, segs=8), 0, luz=True)
    c.peca(g, c.esfera((x, y + h * 0.12, z), r * 0.95, l1, segs=8, aneis=5), 0, luz=True)
    c.peca(g, c.cilindro((x, y, z + 0.002), h * 0.62, r * 0.6, l2, r_topo=0.0, segs=8), 0, luz=True)
    c.oscilar_multi(g, [("esc", "y", 0.22, ciclos, fase), ("esc", "x", 0.10, ciclos * 2 if ciclos < 6 else 6, fase + 0.2)])
    return g


def osso(c, centro, comp, esp, linha, rot=(0, 0, 0), segs=6):
    """Osso de cachorro deitado ao longo de x."""
    cx, cy, cz = centro
    h = comp / 2
    r = esp / 2
    obs = [c.cilindro((cx - h, cy, cz), comp, r * 0.55, linha, eixo="x", segs=segs, tampa=False)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            obs.append(c.esfera((cx + sx * h, cy, cz + sz * r * 0.75), r * 0.95, linha, segs=segs, aneis=3))
    ob = c.juntar_obs(obs)
    if rot != (0, 0, 0):
        c.mover(ob, rot=rot, pivo=centro)
    return ob


def retangulo(c, cx, cy, z, w, h, linha):
    """Retângulo plano virado para +z (2 triângulos; ótimo para janelas/telas/decalques)."""
    return c.poligonos([[(cx - w / 2, cy - h / 2, z), (cx + w / 2, cy - h / 2, z), (cx + w / 2, cy + h / 2, z),
                         (cx - w / 2, cy + h / 2, z)]], linha)


def estrelas(c, pai, lista, linha, n_anim=5, z=-7.2, nome="estrela"):
    """Estrelas de 4 pontas: as `n_anim` primeiras pulsam (grupos próprios); o resto fica num grupo fixo."""
    fixas = c.grupo(f"{nome}_fixas", pai=pai)
    for k, (x, y, s) in enumerate(lista):
        if k < n_anim:
            piscante(c, pai, (x, y, z), s, linha, ciclos=[1, 2, 3, 2, 1][k % 5], fase=k * 0.17, nome=f"{nome}{k}")
        else:
            c.peca(fixas, c.poligonos([[(x - s, y, z), (x, y - s * .3, z), (x, y - s, z), (x + s * .3, y, z), (x + s, y, z),
                                         (x, y + s * .3, z), (x, y + s, z), (x - s * .3, y, z)]][:0] or
                                       [[(x - s, y, z), (x, y - s * .3, z), (x + s, y, z), (x, y + s * .3, z)],
                                        [(x - s * .3, y, z), (x, y - s, z), (x + s * .3, y, z), (x, y + s, z)]], linha),
                   0, luz=True)
    return fixas


def vagalumes(c, lista, nome="vagalume", periodo="noite", linha="luz"):
    for k, (x, y, z) in enumerate(lista):
        g = c.grupo(f"{nome}{k}", pivo=(x, y, z), periodo=periodo)
        c.peca(g, c.esfera((x, y, z), 0.035, linha, segs=5, aneis=3), 0, luz=True)
        anim_f(c, g, lambda q, k=k: {"px": 0.25 * math.sin(2 * math.pi * (q / 120.0 + k * 0.2)),
                                     "py": 0.15 * math.sin(2 * math.pi * (q / 80.0 + k * 0.1)),
                                     "pz": 0.15 * math.cos(2 * math.pi * (q / 120.0 + k * 0.2)),
                                     "s": 0.55 + 0.45 * math.sin(2 * math.pi * (q / 40.0 + k * 0.17))}, passo=4)


def orientar(pts, normal=(0, 1, 0)):
    """Inverte a ordem dos pontos se a normal (regra da mão direita) não apontar para `normal`."""
    n = [0.0, 0.0, 0.0]
    for i in range(len(pts)):
        p, q = pts[i], pts[(i + 1) % len(pts)]
        n[0] += (p[1] - q[1]) * (p[2] + q[2])
        n[1] += (p[2] - q[2]) * (p[0] + q[0])
        n[2] += (p[0] - q[0]) * (p[1] + q[1])
    d = n[0] * normal[0] + n[1] * normal[1] + n[2] * normal[2]
    return list(pts) if d >= 0 else list(reversed(pts))


def poli_chao(c, polis, linha):
    return c.poligonos([orientar(p) for p in polis], linha)


def disco_chao(c, x, z, r, linha, n=8, y=0.004, esc_z=1.0, rot=0.0):
    """Polígono plano no chão (manchas de grama, poças, tapetes). Normal +y."""
    pts = [(x + r * math.cos(2 * math.pi * i / n + math.radians(rot)), y,
            z - r * esc_z * math.sin(2 * math.pi * i / n + math.radians(rot))) for i in range(n)]
    return poli_chao(c, [pts], linha)


def pegada(c, g, pos, s, linha, rot=0.0):
    """Pata de cachorro desenhada no chão (almofada + 4 dedos, ~12 triângulos)."""
    x, y, z = pos
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def R(dx, dz):
        return (x + (dx * ca - dz * sa) * s, y + 0.004, z + (dx * sa + dz * ca) * s)
    polis = [[R(-0.5, 0.2), R(-0.5, -0.1), R(0, -0.4), R(0.5, -0.1), R(0.5, 0.2), R(0, 0.5)]]
    for dx, dz in ((-0.62, -0.75), (-0.22, -1.1), (0.22, -1.1), (0.62, -0.75)):
        polis.append([R(dx - 0.14, dz + 0.12), R(dx - 0.14, dz - 0.12), R(dx + 0.14, dz - 0.12), R(dx + 0.14, dz + 0.12)])
    c.peca(g, poli_chao(c, polis, linha), 0)


def bandeirola_fio(c, nome_base, p0, p1, n, cores, flecha=0.12, tam=0.16, rot_amp=6.0, ciclos=2, pai=None,
                   periodo=None, fio="preto", agrupar=3, luz=False):
    """Fio com bandeirinhas triangulares; `agrupar` bandeirinhas por grupo animado (balançam em fases diferentes)."""
    pts = []
    for i in range(13):
        t = i / 12
        pts.append((lerp(p0[0], p1[0], t), lerp(p0[1], p1[1], t) - flecha * 4 * t * (1 - t), lerp(p0[2], p1[2], t)))
    gf = c.grupo(f"{nome_base}_fio", pai=pai, periodo=periodo)
    c.peca(gf, c.tubo(pts, 0.005, segs=4, linhas=fio), 0)
    ng = max(1, n // agrupar)
    grupos = [c.grupo(f"{nome_base}{k}", pivo=(lerp(p0[0], p1[0], (k + 0.5) / ng), lerp(p0[1], p1[1], (k + 0.5) / ng),
                                              lerp(p0[2], p1[2], (k + 0.5) / ng)), pai=pai, periodo=periodo) for k in range(ng)]
    for i in range(n):
        t = (i + 0.5) / n
        x = lerp(p0[0], p1[0], t)
        y = lerp(p0[1], p1[1], t) - flecha * 4 * t * (1 - t)
        z = lerp(p0[2], p1[2], t)
        g = grupos[min(ng - 1, int(t * ng))]
        c.peca(g, c.poligonos([[(x - tam / 2, y, z), (x, y - tam * 1.1, z), (x + tam / 2, y, z)]], cores[i % len(cores)]),
               0.005, luz=luz)
    for k, g in enumerate(grupos):
        c.oscilar(g, "rot", "z", rot_amp, ciclos=ciclos, fase=k * 0.23)


def anim_f(c, g, f, passo=2, interp="LINEAR"):
    """Anima o grupo `g` por função f(q)->dict com chaves opcionais px,py,pz (deslocamento), rx,ry,rz (graus),
    s (escala uniforme), sx,sy,sz. Amostra a cada `passo` quadros (fecha em LOOP: f(LOOP) = f(0)).
    Esconder = s=0.001 (o `vis` do kit força interpolação em degrau, então evitamos)."""
    tr = {}
    qs = list(range(0, LOOP, passo)) + [LOOP]
    mapa = {"px": ("pos", "x"), "py": ("pos", "y"), "pz": ("pos", "z"), "rx": ("rot", "x"), "ry": ("rot", "y"),
            "rz": ("rot", "z"), "sx": ("esc", "x"), "sy": ("esc", "y"), "sz": ("esc", "z")}
    for q in qs:
        d = f(q if q < LOOP else 0)
        if "s" in d:
            d = dict(d)
            s = d.pop("s")
            d.setdefault("sx", s); d.setdefault("sy", s); d.setdefault("sz", s)
        for k, v in d.items():
            tr.setdefault(mapa[k], []).append((q, v))
    # trilhas com chaves ausentes em algum quadro não ocorrem (f devolve sempre as mesmas chaves)
    c.chaves_multi(g, tr, interp=interp)


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def janela_t(q, q0, q1):
    """0..1 dentro da janela [q0,q1]; <0 antes, >1 depois (limitado)."""
    return max(0.0, min(1.0, (q - q0) / float(q1 - q0)))


FONTE = {
    "A": [[(0, 0), (.3, 1), (.6, 0)], [(.12, .4), (.48, .4)]],
    "B": [[(0, 0), (0, 1), (.4, 1), (.55, .88), (.55, .62), (.4, .5), (0, .5)], [(.4, .5), (.58, .38), (.58, .12), (.4, 0), (0, 0)]],
    "C": [[(.6, .85), (.45, 1), (.15, 1), (0, .85), (0, .15), (.15, 0), (.45, 0), (.6, .15)]],
    "D": [[(0, 0), (0, 1), (.35, 1), (.55, .8), (.55, .2), (.35, 0), (0, 0)]],
    "E": [[(.6, 1), (0, 1), (0, 0), (.6, 0)], [(0, .5), (.45, .5)]],
    "F": [[(.6, 1), (0, 1), (0, 0)], [(0, .5), (.45, .5)]],
    "G": [[(.6, .85), (.45, 1), (.15, 1), (0, .85), (0, .15), (.15, 0), (.45, 0), (.6, .15), (.6, .45), (.35, .45)]],
    "H": [[(0, 0), (0, 1)], [(.6, 0), (.6, 1)], [(0, .5), (.6, .5)]],
    "I": [[(.3, 0), (.3, 1)], [(.1, 1), (.5, 1)], [(.1, 0), (.5, 0)]],
    "L": [[(0, 1), (0, 0), (.55, 0)]],
    "M": [[(0, 0), (0, 1), (.3, .5), (.6, 1), (.6, 0)]],
    "N": [[(0, 0), (0, 1), (.6, 0), (.6, 1)]],
    "O": [[(.15, 0), (.45, 0), (.6, .15), (.6, .85), (.45, 1), (.15, 1), (0, .85), (0, .15), (.15, 0)]],
    "P": [[(0, 0), (0, 1), (.42, 1), (.58, .85), (.58, .62), (.42, .5), (0, .5)]],
    "R": [[(0, 0), (0, 1), (.42, 1), (.58, .85), (.58, .62), (.42, .5), (0, .5)], [(.3, .5), (.6, 0)]],
    "S": [[(.58, .85), (.45, 1), (.15, 1), (0, .85), (0, .65), (.15, .52), (.45, .48), (.6, .35), (.6, .15), (.45, 0), (.15, 0),
           (0, .15)]],
    "T": [[(0, 1), (.6, 1)], [(.3, 1), (.3, 0)]],
    "U": [[(0, 1), (0, .15), (.15, 0), (.45, 0), (.6, .15), (.6, 1)]],
    "V": [[(0, 1), (.3, 0), (.6, 1)]],
    "X": [[(0, 0), (.6, 1)], [(0, 1), (.6, 0)]],
    "Z": [[(0, 1), (.6, 1), (0, 0), (.6, 0)]],
    "+": [[(.3, .2), (.3, .8)], [(.05, .5), (.55, .5)]],
    "-": [[(.05, .5), (.55, .5)]],
    "$": [[(.58, .8), (.4, .92), (.15, .9), (.05, .75), (.15, .6), (.45, .45), (.55, .3), (.45, .12), (.15, .1), (0, .22)],
          [(.3, 1.0), (.3, 0.0)]],
    "0": [[(.15, 0), (.45, 0), (.6, .15), (.6, .85), (.45, 1), (.15, 1), (0, .85), (0, .15), (.15, 0)]],
    "1": [[(.12, .78), (.3, 1), (.3, 0)]],
    "3": [[(0, .85), (.15, 1), (.45, 1), (.6, .85), (.6, .65), (.45, .52), (.2, .52)], [(.45, .52), (.6, .38), (.6, .15), (.45, 0),
                                                                                    (.15, 0), (0, .15)]],
    "%": [[(0, 0), (.6, 1)], [(.08, .98), (.08, .75), (.2, .75), (.2, .98), (.08, .98)], [(.4, .25), (.4, .02), (.52, .02), (.52, .25), (.4, .25)]],
    " ": [],
}


def texto(c, g, txt, centro, altura, linha, traco=None, z=None, ang=0.0):
    """Letras de traço (fonte simples) viradas para +z, centradas em `centro` (x,y,z). Contorno 0."""
    larg_l = 0.6 * altura
    esp = 0.32 * altura
    total = len(txt) * larg_l + (len(txt) - 1) * esp
    x0 = centro[0] - total / 2
    traco = traco or altura * 0.13
    for i, ch in enumerate(txt.upper()):
        for linha_pts in FONTE.get(ch, []):
            pts = [(x0 + i * (larg_l + esp) + px * altura / 1.0 * 1.0, centro[1] - altura / 2 + py * altura, centro[2])
                   for px, py in linha_pts]
            c.peca(g, c.tinta(pts, traco, linha=linha, afasta=0.0), 0)
