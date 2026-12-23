package br.casal.gastos.ui

import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.NavigationBarItemDefaults
import androidx.compose.ui.unit.dp
import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.List
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.automirrored.filled.FactCheck
import androidx.compose.material.icons.filled.Savings
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material3.BadgedBox
import androidx.compose.material3.Badge
import androidx.compose.material3.ExtendedFloatingActionButton
import androidx.compose.material3.Icon
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.runtime.derivedStateOf
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.navigation.NavBackStackEntry
import androidx.navigation.NavDestination.Companion.hierarchy
import androidx.navigation.NavGraph.Companion.findStartDestination
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import br.casal.gastos.core.treinador.RotaExterna
import br.casal.gastos.data.TransactionRepository
import br.casal.gastos.ui.screens.EditTransactionScreen
import br.casal.gastos.ui.screens.MascotScreen
import br.casal.gastos.ui.screens.RepetidosResolvidos
import br.casal.gastos.ui.screens.ReviewScreen
import br.casal.gastos.ui.screens.contarDuasVezes
import br.casal.gastos.ui.screens.RotinaScreen
import br.casal.gastos.ui.screens.SettingsScreen
import br.casal.gastos.ui.screens.SummaryScreen
import br.casal.gastos.ui.screens.TransactionsScreen
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.scaleIn
import androidx.compose.animation.scaleOut
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.consumeWindowInsets
import androidx.compose.material.icons.filled.Screenshot
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import br.casal.gastos.prints.PrintsInbox
import br.casal.gastos.ui.prints.LerPrintScreen
import br.casal.gastos.ui.theme.Espaco
import br.casal.gastos.ui.theme.TextoQueCabe
import br.casal.gastos.ui.treinador.CheckinSheet
import br.casal.gastos.ui.treinador.ConquistasScreen
import br.casal.gastos.ui.treinador.ContasFixasScreen
import br.casal.gastos.ui.treinador.DesejosScreen
import br.casal.gastos.ui.treinador.DividasScreen
import br.casal.gastos.ui.treinador.LimitesScreen
import br.casal.gastos.ui.treinador.MetasScreen
import br.casal.gastos.ui.treinador.PlanoScreen
import br.casal.gastos.ui.treinador.TreinadorScreen
import br.casal.gastos.ui.treinador.TreinadorViewModel
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.stateIn

private object Routes {
    const val SUMMARY = "summary"
    const val TRANSACTIONS = "transactions"
    const val REVIEW = "review"
    const val SETTINGS = "settings"
    const val MASCOT = "mascote"
    const val ROTINA = "rotina"
    const val EDIT = "edit?id={id}"
    fun edit(id: String?) = if (id == null) "edit" else "edit?id=${android.net.Uri.encode(id)}"

    // treinador (abertas pelo hub, pelo cartão do Resumo, pelas falas e pelas notificações)
    const val TREINADOR = "treinador"
    const val DIVIDAS = "dividas"
    const val DIVIDA = "divida?id={id}"
    const val PLANO = "plano"
    const val METAS = "metas"
    const val LIMITES = "limites"
    const val CONTAS = "contas"
    const val DESEJOS = "desejos"
    const val CONQUISTAS = "conquistas"
    const val PRINTS = "prints"

    /** Rotas que podem vir de fora (fala, notificação, extra `rota`): o resto é ignorado. */
    val EXTERNAS = setOf(TREINADOR, DIVIDAS, PLANO, METAS, LIMITES, CONTAS, DESEJOS, CONQUISTAS, PRINTS, SUMMARY, REVIEW)

    /** "divida:<uuid>" (vindo de uma fala) vira a rota com argumento; nome fora de [EXTERNAS] é ignorado. */
    fun resolver(rota: String): String? {
        val (nome, id) = RotaExterna.validar(rota, EXTERNAS) ?: return null
        return if (id != null) "divida?id=${android.net.Uri.encode(id)}" else nome
    }
}

private data class TabItem(val route: String, val label: String, val icon: ImageVector)

private val tabs = listOf(
    TabItem(Routes.SUMMARY, "Resumo", Icons.Filled.Home),
    // "Extrato" e não "Lançamentos": com cinco abas o nome comprido seria cortado
    TabItem(Routes.TRANSACTIONS, "Extrato", Icons.AutoMirrored.Filled.List),
    TabItem(Routes.TREINADOR, "Planejar", Icons.Filled.Savings),
    TabItem(Routes.REVIEW, "A revisar", Icons.AutoMirrored.Filled.FactCheck),
    TabItem(Routes.SETTINGS, "Ajustes", Icons.Filled.Settings),
)

class RootViewModel(repository: TransactionRepository, resolvidos: RepetidosResolvidos) : ViewModel() {
    /** Pendentes mais os pares de "Entrou duas vezes?". */
    val pendingCount: StateFlow<Int> =
        combine(repository.observePendingCount(), contarDuasVezes(repository, resolvidos)) { a, b -> a + b }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), 0)
}

/**
 * @param rotaExterna rota pedida de fora (extra `rota` da notificação); [onRotaAberta] avisa que já foi aberta.
 */
@Composable
fun AppNav(rotaExterna: String? = null, onRotaAberta: () -> Unit = {}) {
    val navController = rememberNavController()
    val contexto = androidx.compose.ui.platform.LocalContext.current
    val rootVm = containerViewModel { RootViewModel(it.repository, RepetidosResolvidos(contexto)) }
    val pendingCount by rootVm.pendingCount.collectAsStateWithLifecycle()
    // um só treinador para o app inteiro (escopo da Activity): Resumo, hub e telas leem o mesmo painel
    val treinadorVm = containerViewModel { TreinadorViewModel(it) }
    var checkinAberto by rememberSaveable { mutableStateOf(false) }

    val backStackEntry by navController.currentBackStackEntryAsState()
    val destination = backStackEntry?.destination
    val showTabs = tabs.any { tab -> destination?.hierarchy?.any { it.route == tab.route } == true }
    val showFab = destination?.route == Routes.SUMMARY || destination?.route == Routes.TRANSACTIONS

    // lista do Resumo guardada aqui para o FAB saber se ela está rolando
    val resumoLista = rememberLazyListState()

    /** Abre [route] sem empilhar a mesma tela duas vezes (toque duplo). */
    fun navegar(route: String) {
        navController.navigate(route) { launchSingleTop = true }
    }

    /**
     * Volta só se [entry] ainda é a tela do topo da pilha (vale também com o app em segundo plano). Evita o segundo popBackStack de um
     * toque duplo, que tiraria também a tela de baixo e deixaria o app em branco.
     */
    fun voltar(entry: NavBackStackEntry) {
        if (navController.currentBackStackEntry?.id == entry.id) navController.popBackStack()
    }

    /** [restaurar] = volta para onde a aba estava; false = abre a aba do começo. */
    fun irParaAba(route: String, restaurar: Boolean = true) {
        navController.navigate(route) {
            popUpTo(navController.graph.findStartDestination().id) { saveState = true }
            launchSingleTop = true
            restoreState = restaurar
        }
    }

    /** Rota "do treinador" (fala, cartão, notificação): abas vão como aba; o resto empilha sem repetir. */
    fun abrirRota(rota: String) {
        val destino = Routes.resolver(rota) ?: return
        if (tabs.any { it.route == destino }) irParaAba(destino, restaurar = false) else navegar(destino)
    }

    // notificação / extra `rota` da MainActivity
    LaunchedEffect(rotaExterna) {
        val r = rotaExterna ?: return@LaunchedEffect
        abrirRota(r)
        onRotaAberta()
    }

    // "Compartilhar" de outro app: as imagens chegam na caixa e o app abre a leitura
    val printsPendentes by PrintsInbox.pendentes.collectAsStateWithLifecycle()
    LaunchedEffect(printsPendentes) {
        if (printsPendentes.isNotEmpty() && navController.currentDestination?.route != Routes.PRINTS) navegar(Routes.PRINTS)
    }

    Scaffold(
        bottomBar = {
            if (showTabs) {
                NavigationBar(containerColor = MaterialTheme.colorScheme.surface, tonalElevation = 0.dp) {
                    tabs.forEach { tab ->
                        val selected = destination?.hierarchy?.any { it.route == tab.route } == true
                        NavigationBarItem(
                            selected = selected,
                            onClick = { irParaAba(tab.route) },
                            colors = NavigationBarItemDefaults.colors(
                                indicatorColor = MaterialTheme.colorScheme.primaryContainer,
                                selectedIconColor = MaterialTheme.colorScheme.onPrimaryContainer,
                                selectedTextColor = MaterialTheme.colorScheme.onSurface,
                            ),
                            icon = {
                                // o rótulo já diz o nome da aba: o ícone não repete para o leitor de tela
                                if (tab.route == Routes.REVIEW && pendingCount > 0) {
                                    BadgedBox(badge = { Badge { Text(pendingCount.toString()) } }) {
                                        Icon(tab.icon, contentDescription = null)
                                    }
                                } else {
                                    Icon(tab.icon, contentDescription = null)
                                }
                            },
                            label = { TextoQueCabe(tab.label) },
                        )
                    }
                }
            }
        },
        floatingActionButton = {
            if (showFab) {
                // no Resumo, "Lançar" recolhe para só o ícone quando a lista rola (não cobre o conteúdo)
                val expandido by remember {
                    derivedStateOf { resumoLista.firstVisibleItemIndex == 0 && !resumoLista.isScrollInProgress }
                }
                val noResumo = destination?.route == Routes.SUMMARY
                // lado a lado: empilhados cobririam os botões dos cartões do Resumo
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(Espaco.m)) {
                    // "Ler print" ao lado de "Lançar"; no Resumo some junto quando a lista rola
                    AnimatedVisibility(visible = !noResumo || expandido, enter = fadeIn() + scaleIn(), exit = fadeOut() + scaleOut()) {
                        ExtendedFloatingActionButton(
                            onClick = { navegar(Routes.PRINTS) },
                            icon = { Icon(Icons.Filled.Screenshot, contentDescription = null) },
                            text = { Text("Ler print") },
                            containerColor = MaterialTheme.colorScheme.secondaryContainer,
                            contentColor = MaterialTheme.colorScheme.onSecondaryContainer,
                            shape = RoundedCornerShape(20.dp),
                        )
                    }
                    ExtendedFloatingActionButton(
                        onClick = { navegar(Routes.edit(null)) },
                        expanded = if (noResumo) expandido else true,
                        icon = { Icon(Icons.Filled.Add, contentDescription = null) },
                        text = { Text("Lançar") },
                        containerColor = MaterialTheme.colorScheme.primary,
                        contentColor = MaterialTheme.colorScheme.onPrimary,
                        shape = RoundedCornerShape(20.dp),
                    )
                }
            }
        },
    ) { padding ->
        // o Resumo desenha o palco por baixo da barra de status e o Planejar tem barra de topo própria: só respeitam a de baixo
        val margem = when {
            !showTabs -> PaddingValues()
            destination?.route == Routes.SUMMARY || destination?.route == Routes.TREINADOR ->
                PaddingValues(bottom = padding.calculateBottomPadding())
            else -> padding
        }
        NavHost(
            navController = navController,
            startDestination = Routes.SUMMARY,
            modifier = Modifier.padding(margem).consumeWindowInsets(margem),
        ) {
            composable(Routes.SUMMARY) {
                SummaryScreen(
                    onOpenMascot = { navegar(Routes.MASCOT) },
                    onOpenReview = { irParaAba(Routes.REVIEW) },
                    onOpenTransaction = { id -> navegar(Routes.edit(id)) },
                    onOpenTransactions = { irParaAba(Routes.TRANSACTIONS) },
                    onAdd = { navegar(Routes.edit(null)) },
                    onOpenRotina = { navegar(Routes.ROTINA) },
                    estado = resumoLista,
                    treinador = treinadorVm,
                    onAbrirRota = { abrirRota(it) },
                    onCheckin = { checkinAberto = true },
                    onOpenSettings = { irParaAba(Routes.SETTINGS, restaurar = false) },
                )
            }
            composable(Routes.TRANSACTIONS) {
                TransactionsScreen(onEdit = { id -> navegar(Routes.edit(id)) })
            }
            composable(Routes.REVIEW) {
                ReviewScreen(onEdit = { id -> navegar(Routes.edit(id)) })
            }
            composable(Routes.SETTINGS) { SettingsScreen(
                    onOpenMascot = { navegar(Routes.MASCOT) },
                    onOpenRotina = { navegar(Routes.ROTINA) },
                    onOpenTreinador = { irParaAba(Routes.TREINADOR) },
                )
            }
            composable(Routes.MASCOT) { entry ->
                MascotScreen(
                    onBack = { voltar(entry) },
                    onOpenRotina = { navegar(Routes.ROTINA) },
                )
            }
            composable(Routes.ROTINA) { entry -> RotinaScreen(onBack = { voltar(entry) }) }

            // ---- treinador ----
            composable(Routes.TREINADOR) {
                TreinadorScreen(
                    vm = treinadorVm,
                    onAbrir = { abrirRota(it) },
                    onCheckin = { checkinAberto = true },
                )
            }
            composable(Routes.DIVIDAS) { entry ->
                DividasScreen(treinadorVm, onBack = { voltar(entry) }, onAbrirPlano = { navegar(Routes.PLANO) })
            }
            composable(
                route = Routes.DIVIDA,
                arguments = listOf(navArgument("id") { type = NavType.StringType; nullable = true; defaultValue = null }),
            ) { entry ->
                DividasScreen(
                    treinadorVm,
                    onBack = { voltar(entry) },
                    onAbrirPlano = { navegar(Routes.PLANO) },
                    focoId = entry.arguments?.getString("id"),
                )
            }
            composable(Routes.PLANO) { entry ->
                PlanoScreen(treinadorVm, onBack = { voltar(entry) }, onAbrirDividas = { navegar(Routes.DIVIDAS) })
            }
            composable(Routes.METAS) { entry -> MetasScreen(treinadorVm, onBack = { voltar(entry) }) }
            composable(Routes.LIMITES) { entry -> LimitesScreen(treinadorVm, onBack = { voltar(entry) }) }
            composable(Routes.CONTAS) { entry -> ContasFixasScreen(treinadorVm, onBack = { voltar(entry) }) }
            composable(Routes.DESEJOS) { entry -> DesejosScreen(treinadorVm, onBack = { voltar(entry) }) }
            composable(Routes.CONQUISTAS) { entry -> ConquistasScreen(treinadorVm, onBack = { voltar(entry) }) }
            composable(Routes.PRINTS) { entry ->
                LerPrintScreen(
                    onBack = { voltar(entry) },
                    onConcluido = { n, jaExistiam ->
                        treinadorVm.printLido(n)
                        val msg = when {
                            jaExistiam == 0 -> if (n == 1) "1 lançamento salvo" else "$n lançamentos salvos"
                            else -> "$n ${if (n == 1) "salvo" else "salvos"}, $jaExistiam já ${if (jaExistiam == 1) "existia" else "existiam"}"
                        }
                        android.widget.Toast.makeText(contexto, msg, android.widget.Toast.LENGTH_LONG).show()
                        voltar(entry)
                    },
                )
            }
            composable(
                route = Routes.EDIT,
                arguments = listOf(
                    navArgument("id") {
                        type = NavType.StringType
                        nullable = true
                        defaultValue = null
                    },
                ),
            ) { entry ->
                EditTransactionScreen(
                    transactionId = entry.arguments?.getString("id"),
                    onClose = { voltar(entry) },
                )
            }
        }
    }

    if (checkinAberto) {
        CheckinSheet(
            vm = treinadorVm,
            pendentesRevisao = pendingCount,
            onFechar = { checkinAberto = false },
            onAbrirRevisao = {
                checkinAberto = false
                irParaAba(Routes.REVIEW)
            },
        )
    }
}
