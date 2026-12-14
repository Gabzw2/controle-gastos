package br.casal.gastos.cenario

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.BlendMode
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.rotate
import br.casal.gastos.core.cenario.Ambiente
import br.casal.gastos.core.cenario.Estacao
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.exp
import kotlin.math.floor
import kotlin.math.max
import kotlin.math.min
import kotlin.math.pow
import kotlin.math.roundToInt
import kotlin.math.sin

private const val TAU = (2 * PI).toFloat()
private val PATH_A = Path()
private val PATH_B = Path()
private val BUF = FloatArray(6)

private fun sn(x: Float): Float = sin(TAU * x)
private fun fr(x: Float): Float = x - floor(x)
private fun hs(i: Int, salt: Int): Float = EstacaoParticulas.hash01(i, salt)
private fun C(argb: Long, a: Float = 1f) = Color(argb).copy(alpha = a.coerceIn(0f, 1f))
private fun ss(x: Float): Float { val u = x.coerceIn(0f, 1f); return u * u * (3f - 2f * u) }

/** Brilho suave (6 círculos aditivos concêntricos, sem borda visível) centrado em (x,y) de tela. */
private fun DrawScope.brilho(x: Float, y: Float, r: Float, cor: Color, a: Float) {
    if (a <= 0.004f) return
    for (i in 0 until 6) {
        val k = 1f - i * 0.16f
        drawCircle(cor.copy(alpha = (a * (0.06f + 0.05f * i)).coerceIn(0f, 1f)), r * k, Offset(x, y), blendMode = BlendMode.Plus)
    }
}

// ======================================================================================== FUNDO

internal fun DrawScope.fundoEstacao(e: Estacao) {
    val c = EST
    drawRect(CeuBrush.get(e, size.height), alpha = c.k)
    when (e) {
        Estacao.PRIMAVERA -> bokehPrimavera(c)
        Estacao.VERAO -> raiosVerao(c)
        Estacao.OUTONO -> soBaixoOutono(c)
        Estacao.INVERNO -> neveFundo(c)
        Estacao.FESTAS -> { bokehFestas(c); fogosFundo(c) }
        Estacao.PADRAO -> {}
    }
}

private fun DrawScope.bokehPrimavera(c: EstCtx) {
    val cores = longArrayOf(0xFFFFB3D1, 0xFFFFF2A8, 0xFFC8F5A0, 0xFFFFD0F0)
    for (i in 0 until 8) {
        val wx = i * 150f + 40f + hs(i, 91) * 60f
        val wy = 40f + hs(i, 92) * 150f
        val x = c.sx(wx, 0.3f); val y = c.sy(wy, 0.3f)
        val r = (14f + hs(i, 93) * 18f) * c.s
        if (x < -r || x > size.width + r) continue
        val a = 0.10f * (0.6f + 0.4f * sn((2 + i % 3) * c.fase + hs(i, 94))) * c.k
        drawCircle(C(cores[i % 4], a), r, Offset(x, y), blendMode = BlendMode.Plus)
        drawCircle(C(cores[i % 4], a * 0.7f), r * 0.6f, Offset(x, y), blendMode = BlendMode.Plus)
    }
}

private fun DrawScope.raiosVerao(c: EstCtx) {
    val s = c.s
    // sol alto e à direita, preso ao mundo com paralaxe suave
    val sx = c.sx(780f, 0.5f); val sy = c.sy(10f, 0.5f)
    brilho(sx, sy, 150f * s, C(0xFFFFE9A0), 0.8f * c.k)
    val ang0 = 0.26f
    for (i in 0 until 5) {
        val ang = ang0 + i * 0.13f + 0.025f * sn(c.fase + i * 0.2f)
        val len = 560f * s
        val half = (26f + i * 11f) * s
        val dx = -sin(ang) ; val dy = cos(ang)       // direção do raio (para baixo e à esquerda)
        val ex = sx + dx * len; val ey = sy + dy * len
        val nx = dy; val ny = dx                      // normal
        val pulso = 0.65f + 0.35f * sn(2 * c.fase + i * 0.23f)
        for (camada in 0 until 2) {
            val w = if (camada == 0) 1f else 0.45f
            PATH_A.reset()
            PATH_A.moveTo(sx - nx * 4f * s * w, sy + ny * 4f * s * w)
            PATH_A.lineTo(sx + nx * 4f * s * w, sy - ny * 4f * s * w)
            PATH_A.lineTo(ex + nx * half * w, ey - ny * half * w)
            PATH_A.lineTo(ex - nx * half * w, ey + ny * half * w)
            PATH_A.close()
            drawPath(PATH_A, C(0xFFFFF2C0, (if (camada == 0) 0.085f else 0.10f) * pulso * c.k), blendMode = BlendMode.Plus)
        }
    }
}

private fun DrawScope.soBaixoOutono(c: EstCtx) {
    val s = c.s
    val sx = c.sx(150f, 0.4f); val sy = c.sy(330f, 0.4f)
    val pulso = 0.85f + 0.15f * sn(c.fase)
    brilho(sx, sy, 190f * s, C(0xFFFF9B45), 0.38f * pulso * c.k)
    // feixes baixos e quentes entre as folhas
    for (i in 0 until 3) {
        val x0 = c.sx(260f + i * 230f, 0.55f)
        PATH_A.reset()
        PATH_A.moveTo(x0, 0f); PATH_A.lineTo(x0 + 26f * s, 0f)
        PATH_A.lineTo(x0 - 70f * s, size.height); PATH_A.lineTo(x0 - 120f * s, size.height); PATH_A.close()
        drawPath(PATH_A, C(0xFFFFC27A, 0.035f * (0.7f + 0.3f * sn(c.fase * 2 + i * 0.33f)) * c.k), blendMode = BlendMode.Plus)
    }
}

private fun DrawScope.neveFundo(c: EstCtx) {
    val s = c.s
    // névoa fria rasteira que anda devagar (loop: 1 volta por ciclo)
    for (i in 0 until 4) {
        val wx = fr(hs(i, 71) + c.fase) * 1500f - 220f
        val x = c.sx(wx, 0.8f); val y = c.sy(YC - 10f - i * 8f, 0.9f)
        drawOval(C(0xFFEAF4FF, 0.09f * c.k), Offset(x - 150f * s, y - 20f * s), Size(300f * s, 40f * s))
    }
    brilho(c.sx(300f, 0.3f), c.sy(40f, 0.3f), 150f * s, C(0xFFBFDDFF), 0.22f * c.k)
}

private fun DrawScope.bokehFestas(c: EstCtx) {
    val cores = longArrayOf(0xFFFF4A4A, 0xFFFFD23B, 0xFF4ADF80, 0xFF4AA8FF, 0xFFFF5FD2)
    for (i in 0 until 9) {
        val wx = i * 130f + hs(i, 81) * 60f
        val wy = 24f + hs(i, 82) * 190f
        val x = c.sx(wx, 0.3f); val y = c.sy(wy, 0.3f)
        val r = (8f + hs(i, 83) * 12f) * c.s
        if (x < -r || x > size.width + r) continue
        val a = 0.09f * (0.5f + 0.5f * max(0f, sn(3 * c.fase + hs(i, 84)))) * c.k
        drawCircle(C(cores[i % 5], a), r, Offset(x, y), blendMode = BlendMode.Plus)
    }
}

private val FOGO_CORES = longArrayOf(0xFFFFD36B, 0xFFFF6FB0, 0xFF6FE0FF, 0xFFFF5050, 0xFFB6FF6B, 0xFFB58CFF)

private fun DrawScope.fogosFundo(c: EstCtx) {
    val n = EstacaoParticulas.fogos(c.amb)
    val pesoAmb = if (c.amb == Ambiente.LAZER) 1f else 0.4f
    val am = pesoAmb * (0.3f + 0.7f * c.noite) * c.k
    if (am < 0.02f) return
    val s = c.s
    val rodadas = 4
    for (b in 0 until n) {
        val ph = c.fase * rodadas + b.toFloat() / n * 0.9f + (if (n == 1) 0.15f else 0f)
        val rr = floor(ph).toInt()
        val r = ((rr % rodadas) + rodadas) % rodadas
        val p = ph - rr
        val id = r * 7 + b
        val lx = 40f + hs(id, 3) * 430f
        val ly = 36f + hs(id, 4) * 90f
        val cor = FOGO_CORES[(hs(id, 5) * FOGO_CORES.size).toInt().coerceIn(0, FOGO_CORES.size - 1)]
        val cx = c.sx(lx, 0.3f); val cy = c.sy(ly, 0.5f)
        if (p < 0.14f) {
            val q = p / 0.14f
            val y = cy + (1f - q) * 150f * s
            drawLine(C(0xFFFFE8B0, 0.8f * am), Offset(cx, y), Offset(cx, y + 12f * s), strokeWidth = 1.6f * s, cap = StrokeCap.Round, blendMode = BlendMode.Plus)
        } else {
            val q = ((p - 0.14f) / 0.62f)
            if (q <= 1f) {
                val raio = 72f * (1f - (1f - q) * (1f - q))
                val raioTrilha = 72f * (1f - (1f - max(0f, q - 0.14f)).pow(2))
                val a = (1f - q).pow(1.3f) * am
                if (q < 0.18f) brilho(cx, cy, 30f * s * (1f - q / 0.18f), C(0xFFFFF0C8), 0.7f * am)
                for (j in 0 until EstacaoParticulas.FOGOS_FAISCAS) {
                    val ang = TAU * (j.toFloat() / EstacaoParticulas.FOGOS_FAISCAS + 0.04f * hs(id * 13 + j, 6))
                    val sombraG = 16f * q * q
                    val x1 = cx + cos(ang) * raio * s; val y1 = cy + (sin(ang) * raio + sombraG) * s
                    val x0 = cx + cos(ang) * raioTrilha * s; val y0 = cy + (sin(ang) * raioTrilha + 16f * max(0f, q - 0.14f).pow(2)) * s
                    drawLine(C(cor, 0.7f * a), Offset(x0, y0), Offset(x1, y1), strokeWidth = 2f * s, cap = StrokeCap.Round, blendMode = BlendMode.Plus)
                    drawCircle(C(cor, a), 2f * s, Offset(x1, y1), blendMode = BlendMode.Plus)
                }
            }
        }
    }
}

// ======================================================================================== MEIO

internal fun DrawScope.meioEstacao(e: Estacao) {
    val c = EST
    when (e) {
        Estacao.PRIMAVERA -> floresChao(c)
        Estacao.VERAO -> calorChao(c)
        Estacao.OUTONO -> montinhosFolhas(c)
        Estacao.INVERNO -> { neveChao(c); beiralNeve(c) }
        Estacao.FESTAS -> { guirlandas(c); enfeiteAmbiente(c) }
        Estacao.PADRAO -> {}
    }
}

private fun visivel(c: EstCtx, wx: Float, folga: Float, f: Float = 1f) = wx > c.camX * f - folga && wx < c.camX * f + 320f + folga

private fun DrawScope.floresChao(c: EstCtx) {
    val s = c.s
    val cores = longArrayOf(0xFFFF7FA8, 0xFFFFFFFF, 0xFFFFD84A, 0xFFB58CFF, 0xFFFF8A6A, 0xFFFFA8C8)
    val passo = 26f
    val i0 = max(0, floor((c.camX - 24f) / passo).toInt()); val i1 = min(40, floor((c.camX + 344f) / passo).toInt())
    for (passada in 0 until 2) for (i in i0..i1) {
        val wx = i * passo + hs(i, 60) * 20f
        val prof = hs(i, 62)
        val by = YC + 5f + prof * 36f
        if ((passada == 0) != (prof < 0.4f)) continue
        val esc = 0.8f + prof * 0.4f
        val x = c.sx(wx); val y = c.sy(by)
        val vento = sn(2 * c.fase + wx / 220f) * 1.8f * s
        // tufo de grama
        val g = C(0xFF3F9A34, 0.95f * c.k)
        for (b in -1..1) drawLine(g, Offset(x + (b * 3f + 9f) * s, y), Offset(x + (b * 5f + 9f) * s + vento, y - (7f + abs(b) * -1.5f) * s * esc), strokeWidth = 1.5f * s, cap = StrokeCap.Round)
        if (hs(i, 61) < 0.2f) continue
        val h = (9f + hs(i, 63) * 9f) * esc * s
        val cor = cores[(hs(i, 64) * cores.size).toInt().coerceIn(0, cores.size - 1)]
        drawLine(C(0xFF3A8F30, c.k), Offset(x, y), Offset(x + vento, y - h), strokeWidth = 1.5f * s, cap = StrokeCap.Round)
        drawCircle(C(0xFF3A8F30, c.k), 1.6f * s, Offset(x + vento * 0.4f, y - h * 0.45f))
        val hx = x + vento; val hy = y - h
        val pr = 2.6f * s * esc
        for (p in 0 until 5) {
            val ang = TAU * p / 5f + 0.4f
            drawCircle(C(cor, c.k), pr, Offset(hx + cos(ang) * pr * 1.05f, hy + sin(ang) * pr * 1.05f))
        }
        drawCircle(C(0xFFFFE15A, c.k), pr * 0.7f, Offset(hx, hy))
    }
}

private fun DrawScope.calorChao(c: EstCtx) {
    val s = c.s
    // reverberação do chão quente + 3 faixas de ar ondulando que sobem
    val yb = c.sy(YC - 6f)
    drawRect(C(0xFFFFC070, 0.05f * (0.8f + 0.2f * sn(2 * c.fase)) * c.k), Offset(0f, yb), Size(size.width, 40f * s), blendMode = BlendMode.Plus)
    for (j in 0 until 3) {
        val u = fr(2 * c.fase + j / 3f)
        val wy = YC + 24f - 70f * u
        val y = c.sy(wy)
        val a = 0.07f * sin(PI.toFloat() * u) * c.k
        if (a < 0.004f) continue
        PATH_A.reset()
        var x = -8f * s
        var first = true
        while (x <= size.width + 8f * s) {
            val yy = y + sin((x / s + c.camX) / 11f + TAU * (4 * c.fase + j * 0.31f)) * 2.2f * s
            if (first) { PATH_A.moveTo(x, yy); first = false } else PATH_A.lineTo(x, yy)
            x += 8f * s
        }
        drawPath(PATH_A, C(0xFFFFF4D0, a), style = Stroke(6f * s), blendMode = BlendMode.Plus)
    }
}

private fun DrawScope.montinhosFolhas(c: EstCtx) {
    val s = c.s
    val cores = longArrayOf(0xFFE8801C, 0xFFC93C1E, 0xFFE9B02E, 0xFFA5521E, 0xFFD9662A)
    // folhas soltas no piso
    val passo = 58f
    val i0 = max(0, floor((c.camX - 20f) / passo).toInt()); val i1 = min(18, floor((c.camX + 340f) / passo).toInt())
    for (i in i0..i1) {
        val wx = i * passo + hs(i, 70) * 40f
        val wy = YC + 6f + hs(i, 71) * 38f
        val cor = cores[(hs(i, 72) * 5).toInt().coerceIn(0, 4)]
        val x = c.sx(wx); val y = c.sy(wy)
        rotate(hs(i, 73) * 180f - 90f, Offset(x, y)) {
            drawOval(C(cor, 0.9f * c.k), Offset(x - 4.2f * s, y - 2.2f * s), Size(8.4f * s, 4.4f * s))
        }
    }
    // montinhos
    val pm = 150f
    val m0 = max(0, floor((c.camX - 80f) / pm).toInt()); val m1 = min(7, floor((c.camX + 400f) / pm).toInt())
    for (m in m0..m1) {
        val wx = m * pm + 50f + hs(m, 74) * 70f
        val by = YC + 12f + hs(m, 75) * 18f
        val w = (24f + hs(m, 76) * 16f) * s
        val h = (13f + hs(m, 77) * 7f) * s
        val x = c.sx(wx); val y = c.sy(by)
        drawOval(C(0xFF3A1E0C, 0.35f * c.k), Offset(x - w * 1.1f, y - 4f * s), Size(w * 2.2f, 10f * s))
        drawOval(C(0xFF8C4A1C, 0.95f * c.k), Offset(x - w, y - h * 0.5f), Size(w * 2f, h * 1.1f))
        for (j in 0 until 14) {
            val u = hs(m * 31 + j, 78) * 2f - 1f
            val topo = (1f - u * u) * h
            val py = y - hs(m * 31 + j, 79) * topo + 1f * s
            val px = x + u * w * 0.9f
            val cor = cores[(hs(m * 31 + j, 80) * 5).toInt().coerceIn(0, 4)]
            rotate(hs(m * 31 + j, 81) * 160f - 80f, Offset(px, py)) {
                drawOval(C(cor, c.k), Offset(px - 4.4f * s, py - 2.4f * s), Size(8.8f * s, 4.8f * s))
            }
        }
    }
}

private fun nevePerfil(wx: Float): Float {
    var y = YC + 5f + 3.5f * sin(wx / 41f + 1f) + 2f * sin(wx / 17f)
    for (d in 0 until 6) {
        val xd = 90f + d * 170f + hs(d, 55) * 60f
        val hd = 4f + hs(d, 56) * 7f
        val wd = 45f + hs(d, 57) * 30f
        val z = (wx - xd) / wd
        y -= hd * exp(-z * z)
    }
    val e1 = wx / 70f; val e2 = (1024f - wx) / 70f
    y -= 28f * exp(-e1 * e1) + 28f * exp(-e2 * e2)
    return y
}

private fun DrawScope.neveChao(c: EstCtx) {
    val s = c.s
    val x0 = c.camX - 12f; val x1 = c.camX + 332f
    val passo = 8f
    val base = c.sy(500f)
    for (camada in 0 until 2) {
        PATH_A.reset()
        var wx = x0
        val dy = if (camada == 0) 3f else 0f
        PATH_A.moveTo(c.sx(wx), base)
        while (wx <= x1 + passo) { PATH_A.lineTo(c.sx(wx), c.sy(nevePerfil(wx) + dy)); wx += passo }
        PATH_A.lineTo(c.sx(wx), base); PATH_A.close()
        drawPath(PATH_A, if (camada == 0) C(0xFF9DB8DA, 0.7f * c.k) else C(0xFFEEF5FF, 0.96f * c.k))
    }
    PATH_A.reset()
    var wy2 = x0
    PATH_A.moveTo(c.sx(wy2), base)
    while (wy2 <= x1 + passo) { PATH_A.lineTo(c.sx(wy2), c.sy(nevePerfil(wy2) + 20f)); wy2 += passo }
    PATH_A.lineTo(c.sx(wy2), base); PATH_A.close()
    drawPath(PATH_A, C(0xFFB4CCEA, 0.38f * c.k))
    // fio de luz no topo + brilhos
    PATH_B.reset()
    var wx = x0
    PATH_B.moveTo(c.sx(wx), c.sy(nevePerfil(wx)))
    while (wx <= x1) { wx += passo; PATH_B.lineTo(c.sx(wx), c.sy(nevePerfil(wx))) }
    drawPath(PATH_B, C(0xFFFFFFFF, 0.9f * c.k), style = Stroke(1.4f * s))
    for (i in 0 until EstacaoParticulas.NEVE_BRILHOS) {
        val bx = c.camX + hs(i, 58) * 320f
        val by = YC + 12f + hs(i, 59) * 36f
        val tw = max(0f, sn(3 * c.fase + hs(i, 60)))
        val x = c.sx(bx); val y = c.sy(by)
        drawLine(C(0xFFFFFFFF, 0.9f * tw * c.k), Offset(x - 2.6f * s, y), Offset(x + 2.6f * s, y), strokeWidth = 1f * s, blendMode = BlendMode.Plus)
        drawLine(C(0xFFFFFFFF, 0.9f * tw * c.k), Offset(x, y - 2.6f * s), Offset(x, y + 2.6f * s), strokeWidth = 1f * s, blendMode = BlendMode.Plus)
    }
}

private fun DrawScope.beiralNeve(c: EstCtx) {
    // beiral/topo do mundo: só aparece quando a câmera sobe (voo)
    val topoTela = c.sy(0f)
    if (topoTela < -30f * c.s) return
    val s = c.s
    val x0 = c.camX - 12f; val x1 = c.camX + 332f
    PATH_A.reset()
    PATH_A.moveTo(c.sx(x0), c.sy(-10f))
    var wx = x0
    while (wx <= x1 + 6f) { PATH_A.lineTo(c.sx(wx), c.sy(9f + 5f * sin(wx / 23f) + 3f * sin(wx / 9f))); wx += 6f }
    PATH_A.lineTo(c.sx(wx), c.sy(-10f)); PATH_A.close()
    drawPath(PATH_A, C(0xFFF4F9FF, 0.97f * c.k))
    // pingentes de gelo
    val i0 = floor(x0 / 30f).toInt()
    for (i in i0..i0 + 13) {
        if (hs(i, 62) < 0.35f) continue
        val bx = i * 30f + hs(i, 63) * 14f
        val len = 7f + hs(i, 64) * 14f
        val y0 = 12f + 5f * sin(bx / 23f)
        val x = c.sx(bx); val y = c.sy(y0)
        PATH_A.reset(); PATH_A.moveTo(x - 2.4f * s, y); PATH_A.lineTo(x + 2.4f * s, y); PATH_A.lineTo(x, y + len * s); PATH_A.close()
        drawPath(PATH_A, C(0xFFCDE9FF, 0.85f * c.k))
    }
}

// ---- Festas (meio)
private val LUZ_CORES = longArrayOf(0xFFFF3B3B, 0xFFFFD23B, 0xFF3BD16F, 0xFF3BA8FF, 0xFFFF5FD2)

private fun DrawScope.guirlandas(c: EstCtx) {
    val s = c.s
    val ys = floatArrayOf(142f, 54f)
    val vao = 128f; val sag = 18f
    for ((gi, y0) in ys.withIndex()) {
        if (c.sy(y0 + sag + 12f) < -10f || c.sy(y0 - 12f) > size.height + 10f) continue
        val a0 = max(0, floor(c.camX / vao).toInt()); val a1 = min(7, floor((c.camX + 320f) / vao).toInt())
        // fio verde
        for (passo in 0 until 2) {
            PATH_A.reset()
            for (a in a0..a1) {
                val xa = a * vao
                PATH_A.moveTo(c.sx(xa), c.sy(y0))
                PATH_A.quadraticBezierTo(c.sx(xa + vao / 2f), c.sy(y0 + 2f * sag), c.sx(xa + vao), c.sy(y0))
            }
            if (passo == 0) drawPath(PATH_A, C(0xFF16532B, 0.95f * c.k), style = Stroke(6.5f * s, cap = StrokeCap.Round))
            else drawPath(PATH_A, C(0xFF3FAE5A, 0.85f * c.k), style = Stroke(3.2f * s, cap = StrokeCap.Round))
        }
        // laços vermelhos nas pontas + bolinhas douradas no vão
        for (a in a0..a1 + 1) {
            val x = c.sx(a * vao); val y = c.sy(y0)
            drawCircle(C(0xFFD7263D, c.k), 4.4f * s, Offset(x - 3.4f * s, y)); drawCircle(C(0xFFD7263D, c.k), 4.4f * s, Offset(x + 3.4f * s, y))
            drawCircle(C(0xFFFFD34D, c.k), 2.2f * s, Offset(x, y))
            drawLine(C(0xFFD7263D, c.k), Offset(x, y), Offset(x - 4f * s, y + 11f * s), strokeWidth = 2.4f * s, cap = StrokeCap.Round)
            drawLine(C(0xFFD7263D, c.k), Offset(x, y), Offset(x + 4f * s, y + 11f * s), strokeWidth = 2.4f * s, cap = StrokeCap.Round)
        }
        for (a in a0..a1) for (b in 0 until 4) {
            val u = 0.2f + b * 0.2f
            val x = c.sx(a * vao + u * vao); val y = c.sy(y0 + sag * 4f * u * (1f - u) - 1f)
            drawCircle(C(if ((a + b) % 2 == 0) 0xFFD7263D else 0xFFFFD34D, c.k), 2.3f * s, Offset(x, y))
        }
        // luzinhas piscando (várias cores)
        val j0 = floor(c.camX / 16f).toInt(); val j1 = floor((c.camX + 320f) / 16f).toInt()
        for (j in j0..j1) {
            val wx = j * 16f + 8f
            if (wx < 0f || wx > 1024f) continue
            val u = (wx % vao) / vao
            val y = c.sy(y0 + sag * 4f * u * (1f - u) + 4f)
            val x = c.sx(wx)
            val cor = LUZ_CORES[(j + gi * 2).mod(5)]
            val b = 0.3f + 0.7f * (0.5f + 0.5f * sn(8 * c.fase + j * 0.31f + (j % 5) * 0.2f))
            drawLine(C(0xFF10361C, 0.9f * c.k), Offset(x, y - 5f * s), Offset(x, y - 1f * s), strokeWidth = 1.2f * s)
            brilho(x, y, 7f * s, C(cor), 0.5f * b * c.k)
            drawCircle(C(cor, (0.55f + 0.45f * b) * c.k), 2.2f * s, Offset(x, y))
            drawCircle(C(0xFFFFFFFF, 0.5f * b * c.k), 0.8f * s, Offset(x - 0.5f * s, y - 0.6f * s))
        }
    }
}

private fun DrawScope.enfeiteAmbiente(c: EstCtx) {
    when (c.amb) {
        Ambiente.TRABALHO -> arvore(c, 860f)
        Ambiente.CASA -> arvore(c, 190f)
        Ambiente.COMER -> candelabro(c, 512f)
        Ambiente.LAZER -> lanternas(c)
    }
}

private fun DrawScope.arvore(c: EstCtx, wx: Float) {
    if (!visivel(c, wx, 60f)) return
    val s = c.s
    val x = c.sx(wx); val y = c.sy(YC - 2f)
    fun r(v: Float) = v * s * 1.25f
    // presentes
    drawRect(C(0xFFC8283C, c.k), Offset(x - r(42f), y - r(11f)), Size(r(16f), r(11f)))
    drawRect(C(0xFFFFD34D, c.k), Offset(x - r(35f), y - r(11f)), Size(r(2.4f), r(11f)))
    drawRect(C(0xFF2C73D2, c.k), Offset(x + r(26f), y - r(8f)), Size(r(14f), r(8f)))
    drawRect(C(0xFFFFFFFF, c.k), Offset(x + r(32f), y - r(8f)), Size(r(2.4f), r(8f)))
    // tronco e três andares
    drawRect(C(0xFF5A3418, c.k), Offset(x - r(5f), y - r(14f)), Size(r(10f), r(14f)))
    val verdes = longArrayOf(0xFF1A6B38, 0xFF238A48, 0xFF2FA55A)
    val alt = floatArrayOf(14f, 44f, 76f)
    val larg = floatArrayOf(40f, 31f, 22f)
    for (t in 0 until 3) {
        val yb = y - r(alt[t] - 6f + 8f) ; val yt = y - r(alt[t] + 38f)
        PATH_A.reset(); PATH_A.moveTo(x, yt); PATH_A.lineTo(x + r(larg[t]), yb); PATH_A.lineTo(x - r(larg[t]), yb); PATH_A.close()
        drawPath(PATH_A, C(verdes[t], c.k))
        PATH_A.reset(); PATH_A.moveTo(x, yt); PATH_A.lineTo(x + r(larg[t] * 0.35f), yb); PATH_A.lineTo(x - r(larg[t] * 0.1f), yb); PATH_A.close()
        drawPath(PATH_A, C(0xFFFFFFFF, 0.07f * c.k))
        // fio dourado em guirlanda
        PATH_B.reset(); PATH_B.moveTo(x - r(larg[t] * 0.8f), yb - r(5f))
        PATH_B.quadraticBezierTo(x, yb + r(9f), x + r(larg[t] * 0.8f), yb - r(9f))
        drawPath(PATH_B, C(0xFFFFD34D, 0.9f * c.k), style = Stroke(r(1.7f)))
    }
    // bolas coloridas
    val bolas = floatArrayOf(-20f, -12f, 22f, -16f, -8f, -44f, 12f, -52f, 0f, -70f, -16f, -34f, 18f, -30f, 6f, -90f)
    val cb = longArrayOf(0xFFE0293E, 0xFFFFD34D, 0xFF3C8CFF, 0xFFFF77C8)
    for (b in 0 until 8) {
        val bx = x + r(bolas[b * 2]); val by = y + r(bolas[b * 2 + 1] - 8f)
        drawCircle(C(cb[b % 4], c.k), r(3.6f), Offset(bx, by))
        drawCircle(C(0xFFFFFFFF, 0.6f * c.k), r(1.1f), Offset(bx - r(1.2f), by - r(1.2f)))
    }
    // luzinhas piscando
    for (b in 0 until 8) {
        val lx = x + r(bolas[(b * 2 + 4) % 16] * 0.8f + (b % 3 - 1) * 5f); val ly = y + r(bolas[(b * 2 + 5) % 16] - 16f)
        val br = 0.3f + 0.7f * (0.5f + 0.5f * sn(6 * c.fase + b * 0.37f))
        val cor = LUZ_CORES[b % 5]
        brilho(lx, ly, r(7f), C(cor), 0.5f * br * c.k)
        drawCircle(C(cor, (0.6f + 0.4f * br) * c.k), r(1.9f), Offset(lx, ly))
    }
    // estrela
    val ex = x; val ey = y - r(118f)
    val pulso = 0.8f + 0.2f * sn(2 * c.fase)
    brilho(ex, ey, r(20f), C(0xFFFFE68A), 0.7f * pulso * c.k)
    PATH_A.reset()
    for (p in 0 until 10) {
        val rad = if (p % 2 == 0) r(8.5f) else r(3.6f)
        val ang = -PI.toFloat() / 2f + p * PI.toFloat() / 5f
        val px = ex + cos(ang) * rad; val py = ey + sin(ang) * rad
        if (p == 0) PATH_A.moveTo(px, py) else PATH_A.lineTo(px, py)
    }
    PATH_A.close()
    drawPath(PATH_A, C(0xFFFFD84A, c.k))
}

private fun DrawScope.candelabro(c: EstCtx, wx: Float) {
    if (!visivel(c, wx, 50f)) return
    val s = c.s
    val x = c.sx(wx); val y = c.sy(YC - 2f)
    fun r(v: Float) = v * s
    val lat = C(0xFFC79A3A, c.k); val latS = C(0xFF8C6620, c.k)
    drawOval(latS, Offset(x - r(13f), y - r(5f)), Size(r(26f), r(7f)))
    drawOval(lat, Offset(x - r(11f), y - r(7f)), Size(r(22f), r(6f)))
    drawRect(lat, Offset(x - r(2.2f), y - r(46f)), Size(r(4.4f), r(40f)))
    drawCircle(lat, r(4f), Offset(x, y - r(26f)))
    // braços
    PATH_B.reset(); PATH_B.moveTo(x, y - r(36f)); PATH_B.quadraticBezierTo(x - r(18f), y - r(32f), x - r(18f), y - r(46f))
    PATH_B.moveTo(x, y - r(36f)); PATH_B.quadraticBezierTo(x + r(18f), y - r(32f), x + r(18f), y - r(46f))
    drawPath(PATH_B, lat, style = Stroke(r(2.4f), cap = StrokeCap.Round))
    val vx = floatArrayOf(-18f, 0f, 18f); val vy = floatArrayOf(-46f, -52f, -46f)
    for (i in 0 until 3) {
        val cx = x + r(vx[i]); val cy = y + r(vy[i])
        drawRect(C(0xFFF6EBD0, c.k), Offset(cx - r(2.8f), cy - r(14f)), Size(r(5.6f), r(14f)))
        drawRect(C(0xFFE0D0A8, c.k), Offset(cx + r(0.8f), cy - r(14f)), Size(r(2f), r(14f)))
        val f = 0.75f + 0.25f * sn(9 * c.fase + i * 0.37f) + 0.1f * sn(23 * c.fase + i * 0.11f)
        brilho(cx, cy - r(18f), r(26f) * f, C(0xFFFFB454), 0.55f * c.k)
        PATH_A.reset()
        PATH_A.moveTo(cx, cy - r(14f) - r(10f) * f)
        PATH_A.quadraticBezierTo(cx + r(3.8f), cy - r(19f), cx, cy - r(14f))
        PATH_A.quadraticBezierTo(cx - r(3.8f), cy - r(19f), cx, cy - r(14f) - r(10f) * f)
        drawPath(PATH_A, C(0xFFFFC84A, c.k))
        drawCircle(C(0xFFFFF4C0, c.k), r(1.7f), Offset(cx, cy - r(16f)))
    }
    // azevinho aos pés
    for (b in -1..1 step 2) {
        drawOval(C(0xFF1F7A3A, c.k), Offset(x + b * r(15f) - r(6f), y - r(3f)), Size(r(12f), r(5f)))
        drawCircle(C(0xFFD7263D, c.k), r(1.8f), Offset(x + b * r(15f), y - r(1f)))
    }
}

private fun DrawScope.lanternas(c: EstCtx) {
    val s = c.s
    val xs = floatArrayOf(250f, 560f, 800f)
    val y0 = 142f; val sag = 18f
    for (i in 0 until 3) {
        val wx = xs[i]
        if (!visivel(c, wx, 30f)) continue
        val u = (wx % 128f) / 128f
        val yc = y0 + sag * 4f * u * (1f - u)
        val bal = sn(2 * c.fase + i * 0.3f) * 2.5f
        val x = c.sx(wx + bal); val yTop = c.sy(yc + 26f)
        fun r(v: Float) = v * s
        drawLine(C(0xFF5A3418, c.k), Offset(c.sx(wx), c.sy(yc)), Offset(x, yTop), strokeWidth = r(1.2f))
        val vermelho = i != 1
        val corpo = if (vermelho) 0xFFD7263D else 0xFFE8A92E
        brilho(x, yTop + r(11f), r(30f), C(if (vermelho) 0xFFFF7050 else 0xFFFFD070), 0.55f * c.k)
        drawOval(C(corpo, c.k), Offset(x - r(8f), yTop), Size(r(16f), r(22f)))
        drawOval(C(0xFFFFE6A0, 0.55f * c.k), Offset(x - r(4.5f), yTop + r(4f)), Size(r(9f), r(14f)))
        drawRect(C(0xFFFFD34D, c.k), Offset(x - r(4.5f), yTop - r(1f)), Size(r(9f), r(2.6f)))
        drawRect(C(0xFFFFD34D, c.k), Offset(x - r(4.5f), yTop + r(20.4f)), Size(r(9f), r(2.6f)))
        drawLine(C(0xFFFFD34D, c.k), Offset(x, yTop + r(23f)), Offset(x, yTop + r(31f)), strokeWidth = r(1.6f))
    }
}

// ======================================================================================== FRENTE

internal fun DrawScope.frenteEstacao(e: Estacao, respiracao: Boolean) {
    val c = EST
    val camadas = EstacaoParticulas.camadas(e)
    val s = c.s
    val out = c.buf
    for (ci in camadas.indices) {
        val cam = camadas[ci]
        var n = cam.n
        if (e == Estacao.VERAO) n = (n * (0.35f + 0.65f * (1f - c.noite * 0.4f))).roundToInt()
        for (i in 0 until n) {
            EstacaoParticulas.posicao(out, cam, i, c.camX, c.camY, c.fase, c.ciclo)
            val px = out[0] * s; val py = out[1] * s
            if (px < -12f * s || px > size.width + 12f * s || py < -12f * s || py > size.height + 12f * s) continue
            val at = c.att(px, py)
            val a = cam.alfa * c.k * at
            if (a < 0.015f) continue
            when (e) {
                Estacao.PRIMAVERA -> petala(c, px, py, cam, out, a)
                Estacao.OUTONO -> folha(c, px, py, cam, out, a)
                Estacao.INVERNO -> floco(px, py, cam, a, s)
                Estacao.VERAO -> poeira(px, py, cam, out, a, s, c)
                Estacao.FESTAS -> brilhoDourado(px, py, cam, out, a, s, c)
                Estacao.PADRAO -> {}
            }
        }
    }
    when (e) {
        Estacao.PRIMAVERA -> borboletas(c)
        Estacao.VERAO -> vagalumes(c)
        Estacao.INVERNO -> if (respiracao && c.temDrag) respiracaoFria(c)
        else -> {}
    }
}

private val PETALAS = longArrayOf(0xFFFFB3C7, 0xFFFF8FB1, 0xFFFFF4F8, 0xFFFFD7E4)

private fun DrawScope.petala(c: EstCtx, x: Float, y: Float, cam: CamadaPart, o: FloatArray, a: Float) {
    val r = cam.tam * (0.8f + 0.5f * o[3]) * c.s
    val cor = PETALAS[(o[4] * 4f).toInt().coerceIn(0, 3)]
    val giro = o[2] * 360f
    val flip = 0.3f + 0.7f * abs(cos(TAU * (3 * c.fase + o[5])))
    rotate(giro, Offset(x, y)) {
        drawOval(C(cor, a), Offset(x - r * 0.5f * flip, y - r * 0.8f), Size(r * flip, r * 1.6f))
        drawOval(C(0xFFFFFFFF, a * 0.35f), Offset(x - r * 0.25f * flip, y - r * 0.6f), Size(r * 0.5f * flip, r * 0.9f))
    }
}

private val FOLHAS = longArrayOf(0xFFE8801C, 0xFFC93C1E, 0xFFE9B02E, 0xFFA5521E, 0xFFD9662A)

private fun DrawScope.folha(c: EstCtx, x: Float, y: Float, cam: CamadaPart, o: FloatArray, a: Float) {
    val r = cam.tam * (0.75f + 0.5f * o[3]) * c.s
    val cor = FOLHAS[(o[4] * 5f).toInt().coerceIn(0, 4)]
    // balanço de pêndulo preso ao zigue-zague: gira de um lado a outro
    val ba = sn(2f * c.fase + o[5]) * 55f + o[2] * 360f * (if (cam.giro == 0) 0f else 0.25f)
    val flip = 0.45f + 0.55f * abs(cos(TAU * (2 * c.fase + o[4])))
    rotate(ba, Offset(x, y)) {
        PATH_A.reset()
        PATH_A.moveTo(x, y - r)
        PATH_A.quadraticBezierTo(x + r * 0.95f * flip, y - r * 0.1f, x, y + r)
        PATH_A.quadraticBezierTo(x - r * 0.95f * flip, y - r * 0.1f, x, y - r)
        drawPath(PATH_A, C(cor, a))
        drawLine(C(0xFF5A2410, a * 0.6f), Offset(x, y - r * 0.9f), Offset(x, y + r * 1.25f), strokeWidth = 0.8f * c.s)
    }
}

private fun DrawScope.floco(x: Float, y: Float, cam: CamadaPart, a: Float, s: Float) {
    val r = cam.tam * s
    if (cam.f > 1.2f) drawCircle(C(0xFFDCEBFF, a * 0.22f), r * 2.2f, Offset(x, y))
    drawCircle(C(0xFFFFFFFF, a), r, Offset(x, y))
}

private fun DrawScope.poeira(x: Float, y: Float, cam: CamadaPart, o: FloatArray, a: Float, s: Float, c: EstCtx) {
    val tw = 0.45f + 0.55f * max(0f, sn(3 * c.fase + o[5]))
    drawCircle(C(0xFFFFE9A0, a * tw), cam.tam * s * (0.8f + o[3] * 0.6f), Offset(x, y), blendMode = BlendMode.Plus)
}

private fun DrawScope.brilhoDourado(x: Float, y: Float, cam: CamadaPart, o: FloatArray, a: Float, s: Float, c: EstCtx) {
    val tw = max(0f, sn(4 * c.fase + o[5])).pow(2) * 0.85f + 0.15f
    val r = cam.tam * s * (0.7f + 0.5f * o[3]) * (0.5f + 0.5f * tw)
    val cor = if (o[4] < 0.5f) 0xFFFFD86B else 0xFFFFF1B8
    val ca = C(cor, a * tw)
    drawLine(ca, Offset(x - r, y), Offset(x + r, y), strokeWidth = 1.1f * s, cap = StrokeCap.Round, blendMode = BlendMode.Plus)
    drawLine(ca, Offset(x, y - r), Offset(x, y + r), strokeWidth = 1.1f * s, cap = StrokeCap.Round, blendMode = BlendMode.Plus)
    drawCircle(C(cor, a * tw * 0.5f), r * 0.35f, Offset(x, y), blendMode = BlendMode.Plus)
}

private fun DrawScope.vagalumes(c: EstCtx) {
    val s = c.s
    val m = (EstacaoParticulas.VAGALUMES * (0.15f + 0.85f * c.noite)).roundToInt()
    val camada = FIREFLY
    for (i in 0 until m) {
        EstacaoParticulas.posicao(BUF, camada, i, c.camX, c.camY, c.fase, c.ciclo)
        val wobX = sn(3 * c.fase + BUF[3]) * 12f + sn(5 * c.fase + BUF[4]) * 5f
        val x = (BUF[0] + wobX) * s
        // faixa baixa, perto do chão do mundo (segue a câmera em Y)
        val y = c.sy(YC - 20f - fr(BUF[5] * 0.37f + BUF[4]) * 150f + sn(2 * c.fase + BUF[3]) * 8f)
        if (x < -10f || x > size.width + 10f) continue
        val pisca = max(0f, sn(2 * c.fase + BUF[5])).pow(2) * 0.9f + 0.1f
        val at = c.att(x, y)
        val a = c.k * at * pisca * (0.35f + 0.65f * c.noite)
        brilho(x, y, 12f * s, C(0xFFD8FF6A), 0.9f * a)
        drawCircle(C(0xFFF4FFB0, a), 2f * s, Offset(x, y), blendMode = BlendMode.Plus)
    }
}

private val FIREFLY = CamadaPart(14, 24, 1.0f, 0f, 0f, 30f, 1f, 1f)

private val BORB_CORES = longArrayOf(0xFFFF9A3C, 0xFF6FB6FF, 0xFFFFE05A, 0xFFFF8CC8)

private fun DrawScope.borboletas(c: EstCtx) {
    val s = c.s
    for (b in 0 until EstacaoParticulas.BORBOLETAS) {
        val h = hs(b, 40)
        val cx = 140f + b * 250f
        val rx = 80f + 30f * hs(b, 41)
        val ph = c.fase + h
        // figura em 8 (Lissajous 1:2), presa ao mundo
        val wx = cx + rx * sn(ph)
        val wy = YC - 90f - (b % 2) * 55f + 28f * sn(2 * ph) + 6f * sn(7 * c.fase + h)
        val dir = if (cos(TAU * ph) >= 0f) 1f else -1f
        val x = c.sx(wx); val y = c.sy(wy)
        if (x < -20f || x > size.width + 20f) continue
        val a = c.k * c.att(x, y)
        if (a < 0.03f) continue
        val flap = 0.25f + 0.75f * abs(sn(72 * c.fase + h))
        val cor = BORB_CORES[b % 4]
        val w = 7.5f * s
        drawLine(C(0xFF2A1A10, a), Offset(x, y - 3.5f * s), Offset(x, y + 3.5f * s), strokeWidth = 1.4f * s, cap = StrokeCap.Round)
        for (lado in -1..1 step 2) {
            val ox = x + lado * w * 0.55f * flap
            drawOval(C(cor, 0.92f * a), Offset(ox - w * 0.55f * flap, y - 6f * s), Size(w * 1.1f * flap, 6.6f * s))
            drawOval(C(cor, 0.8f * a), Offset(ox - w * 0.4f * flap, y - 0.4f * s), Size(w * 0.8f * flap, 4.6f * s))
            drawCircle(C(0xFFFFFFFF, 0.55f * a), 0.9f * s, Offset(ox, y - 3f * s))
        }
        drawLine(C(0xFF2A1A10, a), Offset(x, y - 3.5f * s), Offset(x + dir * 2.2f * s, y - 7f * s), strokeWidth = 0.8f * s)
    }
}

private fun DrawScope.respiracaoFria(c: EstCtx) {
    val s = c.s
    val mx = c.dgX + c.olhaDir * 84f; val my = c.dgY - 108f
    val env = 0.5f + 0.5f * sn(8 * c.fase)
    for (i in 0 until EstacaoParticulas.SOPROS) {
        val u = fr(15 * c.fase + i / EstacaoParticulas.SOPROS.toFloat())
        val x = c.sx(mx + c.olhaDir * u * 50f)
        val y = c.sy(my - u * u * 34f + sn(3 * c.fase + i * 0.2f) * 2f)
        val r = (4f + u * 15f) * s
        val a = (1f - u).pow(1.6f) * 0.45f * env * c.k
        drawCircle(C(0xFFEAF4FF, a), r, Offset(x, y))
        drawCircle(C(0xFFFFFFFF, a * 0.6f), r * 0.55f, Offset(x - c.olhaDir * 1.5f * s, y))
    }
}
