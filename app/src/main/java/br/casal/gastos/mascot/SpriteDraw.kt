package br.casal.gastos.mascot

import androidx.compose.ui.graphics.BlendMode
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ColorFilter
import androidx.compose.ui.graphics.toArgb

/* Cor do rim e objetos de desenho reaproveitados pelo puppet. */

/** Cor padrão do rim quando não há aura (dourado suave). */
val DefaultRimColor = Color(0xFFFFD98A)

/** Cache de objetos do desenho (evita alocar a cada quadro). Um por mascote. */
class SpritePainterCache {
    private var rimRgb = 0
    private var rimFilter: ColorFilter? = null
    private var glowFilter: ColorFilter? = null

    /** Camadas da aura em bitmap (veja [AuraRaster]). */
    val aura = AuraRaster()

    /**
     * Filtro que tinge a máscara do rim com [c] OPACO. O alfa da cor vai no `alpha` do drawImage: o alfa do rim oscila a
     * cada passo da aura e um ColorFilter novo por quadro seria alocação à toa; este só muda quando o RGB muda.
     */
    fun rimFilter(c: Color): ColorFilter {
        val rgb = c.toArgb() or OPAQUE
        if (rimFilter == null || rgb != rimRgb) {
            rimRgb = rgb
            rimFilter = ColorFilter.tint(Color(rgb), BlendMode.SrcIn)
        }
        return rimFilter!!
    }

    fun glowFilter(): ColorFilter = glowFilter ?: ColorFilter.tint(Color.White, BlendMode.SrcIn).also { glowFilter = it }

    private companion object {
        const val OPAQUE = 0xFF shl 24
    }
}
