package br.casal.gastos.ui

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import br.casal.gastos.ui.theme.GastosTheme
import br.casal.gastos.update.AtualizacaoAutomatica

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            GastosTheme {
                AppNav()
                AtualizacaoAutomatica()
            }
        }
    }
}
