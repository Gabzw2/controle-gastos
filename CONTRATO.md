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
    // mesma conta+valor+tipo dentro de uma janela de 3 min gera a mesma chave
    fun key(bankName: String, amountCents: Long, type: TransactionType, postedAtMillis: Long): String
}

object NotificationParser {
    fun parse(n: BankNotification): ParsedTransaction?   // null = não é transação (propaganda, fatura, etc.)
}
```

## :app (Android) — dados em `br.casal.gastos.data`

```kotlin
enum class TxStatus { CONFIRMED, PENDING_REVIEW }
enum class TxSource { MANUAL, NOTIFICATION, BANK_SYNC }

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
)

class TransactionRepository(dao: TransactionDao) {
    fun observeConfirmed(fromMillis: Long, toMillis: Long): Flow<List<TransactionEntity>>
    fun observePending(): Flow<List<TransactionEntity>>
    suspend fun addManual(entity: TransactionEntity)
    suspend fun addFromNotification(entity: TransactionEntity): Boolean  // false se dedupKey já existe
    suspend fun confirm(id: String)
    suspend fun update(entity: TransactionEntity)
    suspend fun delete(id: String)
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
Compose + Material 3 + Navigation. Abas: Resumo, Lançamentos, A revisar (badge com contagem), Ajustes.
FAB "+" abre AddTransactionScreen (valor, tipo gasto/ganho, descrição, categoria, data, pessoa).

## :app — sincronização do casal (Firebase) em `br.casal.gastos.sync`
Decisão: Firebase Firestore + Firebase Auth anônimo. Os dois celulares entram na mesma "casa" (household)
por um código de 6 caracteres: um cria, o outro digita o código.

- Firestore: `households/{code}` (doc com `members: [uid...]`, `createdAt`) e
  `households/{code}/transactions/{id}` (mesmos campos de TransactionEntity, `updatedAt`, `deleted: Boolean`).
- Só transações **CONFIRMED** sobem para a nuvem; PENDING_REVIEW fica só no celular de quem recebeu a notificação.
- `UserPrefs` ganha `var householdCode: String?`.

```kotlin
class HouseholdSync(repository, prefs) {
    val isConfigured: Boolean                   // FirebaseApp disponível (google-services.json presente)
    suspend fun createHousehold(): String       // gera código, salva em prefs, retorna
    suspend fun joinHousehold(code: String): Boolean
    fun start(scope: CoroutineScope)            // escuta Firestore -> upsert no Room; observa Room -> envia
    suspend fun push(entity: TransactionEntity) // chamado pelo repositório após confirmar/editar/apagar
}
```
O app precisa compilar e rodar **sem** google-services.json (sync desativado, `isConfigured=false`, Ajustes mostra aviso).
`AppContainer` expõe `val sync: HouseholdSync`. O DAO precisa de `upsert(entity)` e `getById(id)`.

## Notas de implementação (agente de dados/sync)
- `TransactionRepository` ganhou `fun observePendingCount(): Flow<Int>` (para o badge de "A revisar").
- `observeConfirmed(from, to)` usa intervalo semiaberto `[from, to)`.
- Sem dependência circular: o repositório expõe `var onChanged: (suspend (TransactionEntity, deleted: Boolean) -> Unit)?`,
  chamado após `addManual/confirm/update/delete` (somente se a entidade é CONFIRMED). O `AppContainer` liga isso a `sync.push(entity, deleted)`.
  Também há `getAllConfirmed()`, `applyRemote()` e `applyRemoteDelete()` usados só pelo sync (não disparam `onChanged`, evitando eco).
- `HouseholdSync(context, repository, prefs)` (recebe `Context` para checar o FirebaseApp). `push(entity, deleted = false)`.
  `createHousehold()` lança exceção se sem Firebase/sem rede; `joinHousehold()` devolve false se o código não existe ou sem rede.
  `start()` é idempotente; criar/entrar numa casa reinicia a escuta automaticamente.
- `UserPrefs.householdCode: String?` existe. Regras do Firestore em `docs/firestore.rules`.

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
