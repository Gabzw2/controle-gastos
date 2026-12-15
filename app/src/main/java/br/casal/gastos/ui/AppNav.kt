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
import androidx.compose.ui.text.style.TextOverflow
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
import br.casal.gastos.data.TransactionRepository
import br.casal.gastos.ui.screens.EditTransactionScreen
import br.casal.gastos.ui.screens.MascotScreen
import br.casal.gastos.ui.screens.ReviewScreen
import br.casal.gastos.ui.screens.RotinaScreen
import br.casal.gastos.ui.screens.SettingsScreen
import br.casal.gastos.ui.screens.SummaryScreen
import br.casal.gastos.ui.screens.TransactionsScreen
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.stateIn

private object Routes {
    const val SUMMARY = "summary"
    const val TRANSACTIONS = "transactions"
    const val REVIEW = "review"
    const val SETTINGS = "settings"
    const val MASCOT = "mascote"
    const val ROTINA = "rotina"
    const val EDIT = "edit?id={id}"
    fun edit(id: String?) = if (id == null) "edit" else "edit?id=$id"
}

private data class TabItem(val route: String, val label: String, val icon: ImageVector)

private val tabs = listOf(
    TabItem(Routes.SUMMARY, "Resumo", Icons.Filled.Home),
    TabItem(Routes.TRANSACTIONS, "Lançamentos", Icons.AutoMirrored.Filled.List),
    TabItem(Routes.REVIEW, "A revisar", Icons.AutoMirrored.Filled.FactCheck),
    TabItem(Routes.SETTINGS, "Ajustes", Icons.Filled.Settings),
)

class RootViewModel(repository: TransactionRepository) : ViewModel() {
    val pendingCount: StateFlow<Int> = repository.observePendingCount()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), 0)
}

@Composable
fun AppNav() {
    val navController = rememberNavController()
    val rootVm = containerViewModel { RootViewModel(it.repository) }
    val pendingCount by rootVm.pendingCount.collectAsStateWithLifecycle()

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

    fun irParaAba(route: String) {
        navController.navigate(route) {
            popUpTo(navController.graph.findStartDestination().id) { saveState = true }
            launchSingleTop = true
            restoreState = true
        }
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
                            label = { Text(tab.label, maxLines = 1, softWrap = false, overflow = TextOverflow.Ellipsis) },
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
                ExtendedFloatingActionButton(
                    onClick = { navegar(Routes.edit(null)) },
                    expanded = if (destination?.route == Routes.SUMMARY) expandido else true,
                    icon = { Icon(Icons.Filled.Add, contentDescription = null) },
                    text = { Text("Lançar") },
                    containerColor = MaterialTheme.colorScheme.primary,
                    contentColor = MaterialTheme.colorScheme.onPrimary,
                    shape = RoundedCornerShape(20.dp),
                )
            }
        },
    ) { padding ->
        NavHost(
            navController = navController,
            startDestination = Routes.SUMMARY,
            // o Resumo desenha o palco do mascote por baixo da barra de status: só respeita a barra de baixo
            modifier = Modifier.padding(
                when {
                    !showTabs -> PaddingValues()
                    destination?.route == Routes.SUMMARY -> PaddingValues(bottom = padding.calculateBottomPadding())
                    else -> padding
                },
            ),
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
                )
            }
            composable(Routes.MASCOT) { entry ->
                MascotScreen(
                    onBack = { voltar(entry) },
                    onOpenRotina = { navegar(Routes.ROTINA) },
                )
            }
            composable(Routes.ROTINA) { entry -> RotinaScreen(onBack = { voltar(entry) }) }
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
}
