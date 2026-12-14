#!/usr/bin/env python3
"""Converte tools/cenarios2d/meta/*.json em app/src/main/java/br/casal/gastos/cenario/CenarioTemas.kt (GERADO: nao edite).

Uso: /usr/bin/python3 tools/cenarios2d/gerar_kotlin.py     (rode depois de gerar os temas; um unico arquivo para todos)
Cada tema vira um conjunto de funcoes pequenas (uma por ambiente) criadas sob demanda e guardadas em cache.
"""
import glob
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
META = os.path.join(HERE, "meta")
OUT = os.path.abspath(os.path.join(HERE, "../../app/src/main/java/br/casal/gastos/cenario/CenarioTemas.kt"))


def cor(h):
    return "0xFF" + h.lstrip("#").upper()


def f(v):
    s = ("%.1f" % float(v)).rstrip("0").rstrip(".") if abs(float(v)) < 1e6 else str(v)
    if "." not in s:
        s += ".0"
    return s + "f"


def lz(l):
    return f"lz({f(l['x'])}, {f(l['y'])}, {f(l['raio'])}, {cor(l['cor'])}, {f(l['forca'])}, TipoLuz.{l['tipo']}, P.{l['plano']})"


def fn(x):
    return f"fl({f(x['x'])}, {f(x['y'])}, {cor(x['cor'])}, {f(x['forca'])}, {f(x['raio'])}, {f(x['prof'])}, {f(x['tremor'])}, {'true' if x['solar'] else 'false'}, P.{x['plano']})"


def em(e):
    return (f"em(TipoParticula.{e['tipo']}, {e['n']}, {f(e['x0'])}, {f(e['y0'])}, {f(e['x1'])}, {f(e['y1'])}, {cor(e['cor'])}, {cor(e['cor2'])}, {f(e['tam'])}, "
            f"{f(e['periodo'])}, {'true' if e['frente'] else 'false'}, {f(e['alfa'])}, P.{e['plano']})")


def vv(v):
    return (f"vv(TipoVivo.{v['tipo']}, P.{v['plano']}, {f(v['x'])}, {f(v['y'])}, {f(v['a'])}, {f(v['b'])}, {cor(v['cor'])}, {cor(v['cor2'])}, {max(1, min(80, v['n']))}, {f(v['alfa'])}, "
            f"{v['seed']}, {f(v['periodo'])}, {'true' if v.get('frente') else 'false'}, {'true' if v.get('plus') else 'false'})")


PARTICULAS = {"RUNA", "BRILHO", "NUVEM", "VENTO", "FOLHA", "BRASA", "FAISCA", "VAGALUME", "VAPOR"}


def separar(m):
    """Emissor com tipo de VIVO (ex. SOBE, NEVE) vira Vivo: area x0..x1 -> x, a; y0..y1 -> y, b."""
    ems, vivos = [], list(m["vivos"])
    for e in m["emissores"]:
        if e["tipo"] in PARTICULAS:
            ems.append(e)
        else:
            vivos.append({"tipo": e["tipo"], "plano": e.get("plano", "MEIO"), "x": e["x0"], "y": e["y0"], "a": e["x1"] - e["x0"], "b": e["y1"] - e["y0"],
                          "cor": e["cor"], "cor2": e["cor2"], "n": e["n"], "alfa": e.get("alfa", 1), "seed": 7, "periodo": e.get("periodo", 6),
                          "frente": e.get("frente", False), "plus": True})
    return ems, vivos


def completar(m, amb=""):
    """Ambiente sem fonte de luz (ou sem luz viva) ganha a que falta, derivada da outra (fonte = luz x 5,5 de raio) ou, sem nenhuma,
    uma luz ambiente na cor do ambiente (sol baixo no exterior, luz central no interior). Devolve (luzes, fontes)."""
    luzes, fontes = list(m["luzes"]), list(m["fontes"])
    if not luzes and not fontes:
        cor = m["luz"]["cor"]
        if amb == "lazer":
            luzes = [dict(x=700.0, y=60.0, raio=260.0, cor=cor, forca=0.4, tipo="PULSO", plano="MEIO")]
            fontes = [dict(x=700.0, y=60.0, cor=cor, forca=0.44, raio=1430.0, prof=60.0, tremor=0.1, solar=True, plano="MEIO")]
        else:
            luzes = [dict(x=512.0, y=120.0, raio=240.0, cor=cor, forca=0.35, tipo="PULSO", plano="MEIO")]
            fontes = [dict(x=512.0, y=120.0, cor=cor, forca=0.385, raio=1320.0, prof=60.0, tremor=0.1, solar=False, plano="MEIO")]
    elif not fontes:
        fontes = [dict(x=l["x"], y=l["y"], cor=l["cor"], forca=min(1.0, l["forca"] * 1.1), raio=l["raio"] * 5.5, prof=40.0, tremor=0.4, solar=False, plano=l["plano"]) for l in luzes[:4]]
    elif not luzes:
        luzes = [dict(x=f["x"], y=f["y"], raio=f["raio"] / 5.5, cor=f["cor"], forca=f["forca"] / 1.1, tipo="PULSO", plano=f["plano"]) for f in fontes[:4]]
    return luzes, fontes


def lista(itens, fmt, ind="            "):
    if not itens:
        return "emptyList()"
    return "listOf(\n" + ",\n".join(ind + fmt(i) for i in itens) + ",\n        )"


def main():
    temas = []
    for p in sorted(glob.glob(os.path.join(META, "*.json"))):
        d = json.load(open(p))
        if d.get("ambientes"):
            temas.append(d)
    L = []
    L.append("// GERADO por tools/cenarios2d/gerar_kotlin.py a partir de tools/cenarios2d/meta/*.json. NAO EDITE A MAO.")
    L.append("package br.casal.gastos.cenario\n")
    L.append("import androidx.compose.ui.graphics.Color")
    L.append("import br.casal.gastos.core.cenario.Ambiente\n")
    L.append("private typealias P = Plano\n")
    L.append("private fun cc(v: Long) = Color(v)")
    L.append("private fun lz(x: Float, y: Float, r: Float, c: Long, f: Float, t: TipoLuz, p: Plano) = LuzCenario(x, y, r, cc(c), f, t, p)")
    L.append("private fun fl(x: Float, y: Float, c: Long, f: Float, r: Float, prof: Float, tr: Float, solar: Boolean, p: Plano) = FonteLuz(x, y, cc(c), f, r, prof, tr, solar, p)")
    L.append("private fun em(t: TipoParticula, n: Int, x0: Float, y0: Float, x1: Float, y1: Float, c: Long, c2: Long, tam: Float, per: Float, fr: Boolean, a: Float, p: Plano) =")
    L.append("    Emissor(t, n, x0, y0, x1, y1, cc(c), cc(c2), tam, per, fr, a, p)")
    L.append("private fun vv(t: TipoVivo, p: Plano, x: Float, y: Float, a: Float, b: Float, c: Long, c2: Long, n: Int, al: Float, seed: Int, per: Float, fr: Boolean, plus: Boolean) =")
    L.append("    Vivo(t, p, x, y, a, b, cc(c), cc(c2), n, al, seed, per, fr, plus)")
    L.append("private fun def(tema: String, a: Ambiente, pasta: String, topo: Long, base: Long, luz: Long, sombra: Long, paleta: List<Long>, luzes: List<LuzCenario>, fontes: List<FonteLuz>, ems: List<Emissor>, vivos: List<Vivo>) =")
    L.append("    CenarioDef(a, \"cenarios2d/$tema/$pasta\", cc(topo), cc(base), luzes, ems, fontes, tema, vivos, cc(luz), cc(sombra), paleta.map { cc(it) })\n")
    L.append("/** Cenários dos temas gerados (todos menos o piloto, que está em [CenarioCatalogo]). Criados sob demanda e guardados em cache. */")
    L.append("internal object CenarioTemas {")
    L.append("    val ids: Set<String> = setOf(" + ", ".join(f'"{t["tema"]}"' for t in temas) + ")\n")
    L.append("    private val cache = HashMap<String, CenarioDef>()\n")
    L.append("    fun def(tema: String, a: Ambiente): CenarioDef? {")
    L.append("        if (tema !in ids) return null")
    L.append("        val k = \"$tema/${a.name}\"")
    L.append("        synchronized(cache) { cache[k]?.let { return it } }")
    L.append("        val d = when (tema) {")
    for t in temas:
        L.append(f'            "{t["tema"]}" -> when (a) {{')
        for amb, nome in (("trabalho", "TRABALHO"), ("lazer", "LAZER"), ("casa", "CASA"), ("comer", "COMER")):
            if amb in t["ambientes"]:
                L.append(f"                Ambiente.{nome} -> {t['tema']}_{amb}()")
            else:
                L.append(f"                Ambiente.{nome} -> return null")
        L.append("            }")
    L.append("            else -> return null")
    L.append("        }")
    L.append("        synchronized(cache) { cache[k] = d }")
    L.append("        return d")
    L.append("    }")
    L.append("}\n")
    for t in temas:
        pal = ", ".join(cor(h) + "L" for h in t.get("paleta", [])[:8])
        for amb, m in t["ambientes"].items():
            L.append(f"private fun {t['tema']}_{amb}(): CenarioDef = def(")
            L.append(f"    \"{t['tema']}\", Ambiente.{amb.upper()}, \"{amb}\", {cor(m['reserva'][0])}L, {cor(m['reserva'][1])}L, {cor(m['luz']['cor'])}L, {cor(m['luz']['sombra'])}L,")
            L.append(f"    listOf({pal}),")
            luzes, fontes = completar(m, amb)
            L.append("    " + lista(luzes, lz).replace("\n", "\n    ") + ",")
            L.append("    " + lista(fontes, fn).replace("\n", "\n    ") + ",")
            ems, vivos = separar(m)
            L.append("    " + lista(ems, em).replace("\n", "\n    ") + ",")
            L.append("    " + lista(vivos, vv).replace("\n", "\n    ") + ",")
            L.append(")\n")
    open(OUT, "w").write("\n".join(L) + "\n")
    print("ok", OUT, len(temas), "temas")


if __name__ == "__main__":
    main()
