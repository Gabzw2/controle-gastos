package br.casal.gastos.mascot

import androidx.compose.ui.graphics.Canvas
import androidx.compose.ui.graphics.Paint
import androidx.compose.ui.graphics.asFrameworkPaint
import androidx.compose.ui.graphics.nativeCanvas

/**
 * Malha do puppet direto no android.graphics.Canvas, reaproveitando os arrays (o Vertices do Compose recria 4 arrays por
 * chamada, 2 a 4 vezes por quadro). É exatamente a chamada que o Compose faz no Android (que ignora o blendMode do
 * drawVertices): mesmo modo (triângulos), mesmas posições/texturas/cores/índices e o mesmo Paint (shader, filtros, alfa).
 * Fica num arquivo à parte por causa do android.*; o harness JVM não o inclui e usa o caminho Compose.
 */
object PuppetMeshNativo : MeshNativo {
    override fun desenhar(canvas: Canvas, pos: FloatArray, tex: FloatArray, cores: IntArray, idx: ShortArray, paint: Paint): Boolean {
        canvas.nativeCanvas.drawVertices(
            android.graphics.Canvas.VertexMode.TRIANGLES, pos.size, pos, 0, tex, 0, cores, 0, idx, 0, idx.size, paint.asFrameworkPaint(),
        )
        return true
    }
}
