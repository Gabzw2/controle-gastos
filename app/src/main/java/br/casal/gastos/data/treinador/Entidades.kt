package br.casal.gastos.data.treinador

import androidx.room.Entity
import androidx.room.Index
import androidx.room.PrimaryKey
import br.casal.gastos.core.treinador.Motivo
import br.casal.gastos.core.treinador.TipoDia
import java.util.UUID

/*
 * Tabelas do treinador (Room v3). Os nomes de coluna são os nomes dos campos e precisam bater com MIGRATION_2_3
 * (AppDatabase): nada de @ColumnInfo(defaultValue), índice só em movimentos.alvoId. Os defaults abaixo são só do
 * Kotlin (não viram DEFAULT no SQL).
 */

enum class TipoMeta { RESERVA, META }
enum class AlvoTipo { DIVIDA, META }
enum class EstadoDesejo { ESPERANDO, COMPROU, DESISTIU }

/** Linha que sobe para households/{casa}/treinador: carimbo, lápide e pendência, como os lançamentos. */
interface Sincronizavel {
    val id: String
    val updatedAtMillis: Long
    val deleted: Boolean
    val syncPending: Boolean
}

@Entity(tableName = "dividas")
data class DividaEntity(
    @PrimaryKey override val id: String = UUID.randomUUID().toString(),
    val nome: String,
    val saldoInicialCents: Long,
    val saldoBaseCents: Long,
    val saldoBaseEmMillis: Long,
    /** 12,5% a.m. = 1250. */
    val jurosCentesimosPctMes: Int,
    val parcelaMinCents: Long,
    /** 1..31. */
    val diaVencimento: Int,
    val criadaEmMillis: Long = System.currentTimeMillis(),
    val quitadaEmMillis: Long? = null,
    override val updatedAtMillis: Long = System.currentTimeMillis(),
    override val deleted: Boolean = false,
    override val syncPending: Boolean = false,
) : Sincronizavel

@Entity(tableName = "metas")
data class MetaEntity(
    @PrimaryKey override val id: String = UUID.randomUUID().toString(),
    val nome: String,
    val tipo: TipoMeta,
    val alvoCents: Long,
    val aporteMensalCents: Long,
    val prazoEpochDay: Long? = null,
    val criadaEmMillis: Long = System.currentTimeMillis(),
    val concluidaEmMillis: Long? = null,
    override val updatedAtMillis: Long = System.currentTimeMillis(),
    override val deleted: Boolean = false,
    override val syncPending: Boolean = false,
) : Sincronizavel

/** Depósito/retirada de meta ou pagamento de dívida. Só se cria ou se apaga (nunca se edita). */
@Entity(tableName = "movimentos", indices = [Index("alvoId")])
data class MovimentoEntity(
    @PrimaryKey override val id: String = UUID.randomUUID().toString(),
    val alvoTipo: AlvoTipo,
    val alvoId: String,
    /** Negativo = retirada (meta). */
    val valorCents: Long,
    val quandoMillis: Long,
    val pessoa: String,
    /** Lançamento criado junto ("lançar também como gasto"). */
    val txId: String? = null,
    override val updatedAtMillis: Long = System.currentTimeMillis(),
    override val deleted: Boolean = false,
    override val syncPending: Boolean = false,
) : Sincronizavel

/** id determinístico "lim:<categoria>": os dois celulares caem no mesmo documento. */
@Entity(tableName = "limites")
data class LimiteEntity(
    @PrimaryKey override val id: String,
    val categoria: String,
    val limiteCents: Long,
    override val updatedAtMillis: Long = System.currentTimeMillis(),
    override val deleted: Boolean = false,
    override val syncPending: Boolean = false,
) : Sincronizavel {
    companion object {
        fun idDe(categoria: String): String = "lim:$categoria"
    }
}

@Entity(tableName = "contas_fixas")
data class ContaFixaEntity(
    @PrimaryKey override val id: String = UUID.randomUUID().toString(),
    val nome: String,
    val valorCents: Long,
    val diaVencimento: Int,
    val categoria: String,
    val ativa: Boolean = true,
    /** "2026-12" quando paga naquele mês. */
    val pagaMes: String? = null,
    override val updatedAtMillis: Long = System.currentTimeMillis(),
    override val deleted: Boolean = false,
    override val syncPending: Boolean = false,
) : Sincronizavel

@Entity(tableName = "desejos")
data class DesejoEntity(
    @PrimaryKey override val id: String = UUID.randomUUID().toString(),
    val nome: String,
    val valorCents: Long,
    val criadoEmMillis: Long = System.currentTimeMillis(),
    val lembrarEmMillis: Long = criadoEmMillis + 24L * 60 * 60 * 1000,
    val estado: EstadoDesejo = EstadoDesejo.ESPERANDO,
    val decididoEmMillis: Long? = null,
    val pessoa: String,
    override val updatedAtMillis: Long = System.currentTimeMillis(),
    override val deleted: Boolean = false,
    override val syncPending: Boolean = false,
) : Sincronizavel

/** Chave/valor da casa: [id] em [ConfigEntity.RENDA], [ConfigEntity.ESTRATEGIA], [ConfigEntity.EXTRA]. */
@Entity(tableName = "config_casa")
data class ConfigEntity(
    @PrimaryKey override val id: String,
    val valor: String,
    override val updatedAtMillis: Long = System.currentTimeMillis(),
    override val deleted: Boolean = false,
    override val syncPending: Boolean = false,
) : Sincronizavel {
    companion object {
        const val RENDA = "rendaMensalCents"
        const val ESTRATEGIA = "estrategia"
        const val EXTRA = "extraDividasCents"
    }
}

// ---- só no aparelho

/** [dia] = LocalDate.toEpochDay(). */
@Entity(tableName = "checkins")
data class CheckinEntity(
    @PrimaryKey val dia: Long,
    val tipo: TipoDia,
    val semGasto: Boolean? = null,
    val criadoEmMillis: Long = System.currentTimeMillis(),
)

@Entity(tableName = "tx_motivos")
data class TxMotivoEntity(
    @PrimaryKey val txId: String,
    val motivo: Motivo,
    val respondidoEmMillis: Long = System.currentTimeMillis(),
)

@Entity(tableName = "conquistas")
data class ConquistaEntity(
    @PrimaryKey val codigo: String,
    val desbloqueadaEmMillis: Long = System.currentTimeMillis(),
    val vista: Boolean = false,
)
