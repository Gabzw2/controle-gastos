package br.casal.gastos.mascot

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue

/**
 * Ponte entre as telas e um [MascotView]: a tela pede ("tocar o clipe X", "reagir a este evento") e fala (o balão
 * alimenta [talk]); o MascotView consome os pedidos no próximo quadro e informa quais clipes o sprite tem.
 * Um controller por MascotView.
 */
class MascotController {
    /** Fala do balão: o balão chama begin/onChar/finish; o MascotView toca o clipe "falar" enquanto digita. */
    val talk = MascotTalk()

    /** Os metadados do sprite já carregaram. */
    var loaded by mutableStateOf(false)
        internal set

    /** Clipes do sprite carregado (vazio = ainda carregando ou sem sprite). */
    var clipNames: Set<String> by mutableStateOf(emptySet())
        internal set

    /** Altura do personagem (topo da cabeça até os pés) como fração do lado do sprite; a tela usa para ancorar balão e alerta na cabeça. */
    @Volatile
    var alturaFrac: Float = 0.6f
        internal set

    /** Clipe de fundo do passeio (andar/voar); null = parado. O balão de fala tem prioridade. */
    fun passear(name: String?) { queue.addLast { it.wander = name } }

    /** A cena dona deste controller; evita que a cena antiga limpe o estado da nova na troca de skin. */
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
