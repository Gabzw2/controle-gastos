package br.casal.gastos.ui

import android.content.Intent
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import br.casal.gastos.core.treinador.RotaExterna
import br.casal.gastos.notifications.EstadoLeitor
import br.casal.gastos.ui.theme.GastosTheme
import br.casal.gastos.update.AtualizacaoAutomatica

class MainActivity : ComponentActivity() {

    /** Rota pedida de fora (notificação do treinador: extra [EXTRA_ROTA]); o AppNav abre e zera. */
    private var rotaExterna by mutableStateOf<String?>(null)

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        // só na 1ª criação: depois de girar a tela a pilha já está restaurada
        if (savedInstanceState == null) rotaExterna = rotaDe(intent)
        setContent {
            GastosTheme {
                AppNav(rotaExterna = rotaExterna, onRotaAberta = { rotaExterna = null })
                AtualizacaoAutomatica()
            }
        }
    }

    override fun onResume() {
        super.onResume()
        EstadoLeitor.religar(this)
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        rotaDe(intent)?.let { rotaExterna = it }
    }

    /** Só aceita o formato de rota do app ("metas", "divida:<uuid>"); o AppNav confere a lista de rotas. */
    private fun rotaDe(i: Intent?): String? = try {
        i?.getStringExtra(EXTRA_ROTA)?.takeIf { RotaExterna.formatoOk(it) }
    } catch (e: RuntimeException) {
        null // extra malformado (BadParcelableException etc.)
    }

    companion object {
        const val EXTRA_ROTA = "rota"
    }
}
