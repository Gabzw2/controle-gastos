# Contrato entre módulos (para quem implementa)

Pacote base: `br.casal.gastos`. Kotlin, Android minSdk 26, targetSdk 35, compileSdk 36.

## :core (Kotlin JVM puro, sem Android) — pacote `br.casal.gastos.core`

```kotlin
enum class TransactionType { EXPENSE, INCOME }

data class BankNotification(
    val packageName: String,
    val title: String,
    val text: String,       // texto completo (bigText se existir)
    val postedAtMillis: Long,
)

data class ParsedTransaction(
    val amountCents: Long,          // sempre positivo
    val type: TransactionType,
    val description: String,        // estabelecimento / pessoa, ou título se não achar
    val bankName: String,           // ex.: "Nubank"
    val category: String,           // de CategoryGuesser
    val occurredAtMillis: Long,
    val dedupKey: String,           // NotificationDedup.key(...)
)

object BankApps {                   // allowlist package -> nome do banco
    fun bankNameFor(packageName: String): String?
    val all: Map<String, String>
}

object MoneyParser {
    fun parseCents(text: String): Long?            // primeiro "R$ 1.234,56" -> 123456
    fun formatBRL(cents: Long): String             // 123456 -> "R$ 1.234,56"
}

object CategoryGuesser {
    val categories: List<String>                    // lista fixa exibida na UI
    fun guess(description: String, type: TransactionType): String
}

object NotificationDedup {
    // banco|tipo|valor|descrição|t<postTime>: só a MESMA notificação repete a chave; o que parecer repetido a pessoa decide
    fun key(bankName: String, amountCents: Long, type: TransactionType, postedAtMillis: Long, description: String = ""): String
}

object NotificationParser {
    fun parse(n: BankNotification): ParsedTransaction?   // null = não é transação (propaganda, fatura, etc.)
}
```

## :app (Android) — dados em `br.casal.gastos.data`

```kotlin
enum class TxStatus { CONFIRMED, PENDING_REVIEW }
enum class TxSource { MANUAL, NOTIFICATION, BANK_SYNC, PRINT }

@Entity(tableName = "transactions", indices = [Index(value = ["dedupKey"], unique = true)])
data class TransactionEntity(
    @PrimaryKey val id: String = UUID.randomUUID().toString(),
    val amountCents: Long,
    val type: TransactionType,      // de :core, TypeConverter salva como String
    val description: String,
    val category: String,
    val person: String,             // quem gastou/recebeu (nome configurado no app)
    val bankName: String?,
    val source: TxSource,
    val status: TxStatus,
    val occurredAtMillis: Long,
    val createdAtMillis: Long = System.currentTimeMillis(),
    val dedupKey: String? = null,   // null para manuais
    val note: String? = null,
    val updatedAtMillis: Long,      // decide conflitos na sincronização
    val deleted: Boolean = false,   // exclusão lógica (lápide)
    val syncPending: Boolean = false,
    val nomeOriginal: String? = null, // só neste aparelho
)

class TransactionRepository(dao: TransactionDao) {
    fun observeConfirmed(fromMillis: Long, toMillis: Long): Flow<List<TransactionEntity>>
    fun observePending(): Flow<List<TransactionEntity>>
    suspend fun addManual(entity: TransactionEntity)
    suspend fun addFromNotification(entity: TransactionEntity): Boolean  // false se dedupKey já existe
    suspend fun confirm(id: String)
    suspend fun update(entity: TransactionEntity): Boolean
    suspend fun delete(id: String)
    suspend fun restore(id: String)
}

class UserPrefs(context: Context) {      // SharedPreferences
    var personName: String               // padrão "Eu"
    var captureEnabled: Boolean          // padrão true
}

class AppContainer(context: Context) {   // DI manual, criado em GastosApp
    val database: AppDatabase
    val repository: TransactionRepository
    val prefs: UserPrefs
}
// GastosApp : Application expõe `lateinit var container: AppContainer`
// Acesso: (context.applicationContext as GastosApp).container
```

## :app — notificações em `br.casal.gastos.notifications`
`BankNotificationListener : NotificationListenerService` → filtra por `BankApps`, chama `NotificationParser.parse`,
salva com `status = PENDING_REVIEW`, `source = NOTIFICATION`, `person = prefs.personName`.
`NotificationAccess.isEnabled(context)` e `NotificationAccess.openSettings(context)`.

## :app — UI em `br.casal.gastos.ui`
Compose + Material 3 + Navigation. Abas: Resumo, Extrato, Planejar, A revisar (com contagem) e Ajustes.
O botão "Lançar" abre `EditTransactionScreen` (valor, tipo gasto/ganho, descrição, categoria, data, pessoa).

## :app — sincronização do casal (Firebase) em `br.casal.gastos.sync`
Firebase Firestore + Firebase Auth anônimo. Os dois celulares entram na mesma "casa" (household) por um código de convite
de 10 caracteres, que vale 24 horas e só serve uma vez. A casa aceita no máximo dois celulares.

- Firestore: `households/{id}` (`members`, `createdAt`), `households/{id}/transactions/{id}`,
  `households/{id}/treinador/{tipo}_{id}` e `invites/{codigo}`. Modelo e permissões em `docs/firestore.rules`.
- Só lançamentos **CONFIRMED** sobem para a nuvem; PENDING_REVIEW fica só no celular que recebeu a notificação.
- `HouseholdSync(context, repository, prefs, treinador)`: `isConfigured`, `start(scope)`, `createHousehold(enviarHistorico)`,
  `generateInvite()`, `joinHousehold(codigo, enviarHistorico)`, `leaveHousehold()`, `removeOtherPhone()`, `requestFlush()`.
- O app compila e roda **sem** `google-services.json` (sincronização desligada).

## Notas de implementação (dados e sincronização)
- `observeConfirmed(from, to)` usa intervalo semiaberto `[from, to)`.
- Sem dependência circular: o repositório expõe `onChanged`, que o `AppContainer` liga a `sync.requestFlush()`.
  `applyRemote()` é usado só pela sincronização e não dispara `onChanged` (evita eco).

## Treinador financeiro (v3 do banco) — pacote A

Lógica pura em `br.casal.gastos.core.treinador` (`PodeGastarHoje`, `Plano`, `Sequencia`, `GatilhosCalc`, `Envelopes`,
`MetasCalc`, `Saude`, `Conquistas`, `PrevisaoMes`, `SemGasto`, `ContasCalc` e `MontarPainel`, que junta tudo num `Painel`).
Dados em `br.casal.gastos.data.treinador` (Room v3, `MIGRATION_2_3` só cria tabelas).

```kotlin
// AppContainer
val treinador: TreinadorRepository     // dívidas, metas, movimentos, limites, contas, desejos, config, check-ins, motivos, conquistas
val painel: PainelTreinador            // observe(zona): Flow<Painel>; agora(zona): Painel; marcarAvisosDados(avisos)

// TransactionRepository (acréscimos)
suspend fun getAtivosEntre(fromMillis: Long, toMillis: Long): List<TransactionEntity>   // CONFIRMED + PENDING_REVIEW, sem apagados
suspend fun addFromPrint(entities: List<TransactionEntity>): Int                       // CONFIRMED, insertIgnore por dedupKey
fun observeGastosSemMotivo(desdeMillis: Long, minCents: Long, pessoa: String): Flow<List<TransactionEntity>>

// TxSource ganhou PRINT (sobe para o Firestore como "MANUAL": as regras publicadas só aceitam os 3 antigos)
// HouseholdSync(context, repository, prefs, treinador) ganhou
val regrasTreinadorDesatualizadas: StateFlow<Boolean>   // Ajustes: "metas e dívidas ainda não sincronizam: atualize as regras"
```

- Sincronizado (`households/{casa}/treinador/{tipo}_{id}`): dívidas, metas, movimentos, limites, contas fixas, desejos e
  config (renda, estratégia, extra). Só no aparelho: check-ins, motivos, conquistas, prefs e prints.
- No documento da meta, o `tipo` da entidade (RESERVA/META) vai como `tipoMeta` (o `tipo` do documento é o discriminador).
- Conquistas liberam só extras novos (`titulo:`, `moldura:`, `emblema:`); skins e estações continuam livres
  (`Conquistas.bloqueio` devolve null para elas).
- É preciso **republicar `docs/firestore.rules`** no console para o treinador sincronizar.
