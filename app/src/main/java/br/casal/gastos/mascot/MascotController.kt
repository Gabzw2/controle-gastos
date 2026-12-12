package br.casal.gastos.mascot

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue

/**
 * Ponte entre as telas e um [MascotView]: a tela pede ("tocar o clipe X", "reagir a este evento") e fala (o balão
 * alimenta [talk]); o MascotView consome os pedidos no próximo quadro e informa quais clipes o modelo tem.
 * Um controller por MascotView.
 */
class MascotController {
    /** Lip-sync do balão de fala: o balão chama begin/onChar/finish; o MascotView aplica a boca e o clipe "falar". */
    val talk = MascotTalk()

    /** O modelo já carregou (com ou sem esqueleto). */
    var loaded by mutableStateOf(false)
        internal set

    /** Clipes glTF do modelo carregado (vazio = modelo procedural, sem esqueleto). */
    var clipNames: Set<String> by mutableStateOf(emptySet())
        internal set

    /** O modelo tem o nó "mandibula" ou "boca" (lip-sync visível). */
    var hasMouth by mutableStateOf(false)
        internal set

    /** A cena (SceneRig) dona deste controller; evita que a cena antiga limpe o estado da nova na troca de skin. */
    internal var owner: Any? = null

    private val queue = ArrayDeque<(MascotClipPlayer) -> Unit>()

    /** Toca o clipe [name] (teste de animação). */
    fun playClip(name: String) { queue.addLast { it.previewClip(name) } }

    /** O mascote reage a [event] (gasto alto, ganho, meta...). */
    fun post(event: MascotEvent?) {
        if (event != null) queue.addLast { it.play(event) }
    }

    internal fun drain(player: MascotClipPlayer) {
        while (queue.isNotEmpty()) queue.removeFirst()(player)
    }
}
