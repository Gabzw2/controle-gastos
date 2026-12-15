package br.casal.gastos.ui

import android.content.Intent
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import br.casal.gastos.ui.theme.GastosTheme
import br.casal.gastos.update.AtualizacaoAutomatica

class MainActivity : ComponentActivity() {

    /** Rota pedida de fora (notificação do treinador: extra [EXTRA_ROTA]); o AppNav abre e zera. */
    private var rotaExterna by mutableStateOf<String?>(null)

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        // só na 1ª criação: depois de girar a tela a pilha já está restaurada
        if (savedInstanceState == null) rotaExterna = intent?.getStringExtra(EXTRA_ROTA)
        setContent {
            GastosTheme {
                AppNav(rotaExterna = rotaExterna, onRotaAberta = { rotaExterna = null })
                AtualizacaoAutomatica()
            }
        }
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        intent.getStringExtra(EXTRA_ROTA)?.let { rotaExterna = it }
    }

    companion object {
        const val EXTRA_ROTA = "rota"
    }
}
