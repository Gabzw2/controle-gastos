package br.casal.gastos.data

import android.content.Context
import androidx.room.Database
import androidx.room.Room
import androidx.room.RoomDatabase
import androidx.room.TypeConverters
import androidx.room.migration.Migration
import androidx.sqlite.db.SupportSQLiteDatabase
import br.casal.gastos.data.treinador.CheckinDao
import br.casal.gastos.data.treinador.CheckinEntity
import br.casal.gastos.data.treinador.ConfigDao
import br.casal.gastos.data.treinador.ConfigEntity
import br.casal.gastos.data.treinador.ConquistaDao
import br.casal.gastos.data.treinador.ConquistaEntity
import br.casal.gastos.data.treinador.ContaFixaDao
import br.casal.gastos.data.treinador.ContaFixaEntity
import br.casal.gastos.data.treinador.DesejoDao
import br.casal.gastos.data.treinador.DesejoEntity
import br.casal.gastos.data.treinador.DividaDao
import br.casal.gastos.data.treinador.DividaEntity
import br.casal.gastos.data.treinador.LimiteDao
import br.casal.gastos.data.treinador.LimiteEntity
import br.casal.gastos.data.treinador.MetaDao
import br.casal.gastos.data.treinador.MetaEntity
import br.casal.gastos.data.treinador.MovimentoDao
import br.casal.gastos.data.treinador.MovimentoEntity
import br.casal.gastos.data.treinador.TxMotivoDao
import br.casal.gastos.data.treinador.TxMotivoEntity

@Database(
    entities = [
        TransactionEntity::class,
        DividaEntity::class, MetaEntity::class, MovimentoEntity::class, LimiteEntity::class,
        ContaFixaEntity::class, DesejoEntity::class, ConfigEntity::class,
        CheckinEntity::class, TxMotivoEntity::class, ConquistaEntity::class,
        NomeLembradoEntity::class,
    ],
    version = 4,
    exportSchema = true,
)
@TypeConverters(Converters::class)
abstract class AppDatabase : RoomDatabase() {
    abstract fun transactionDao(): TransactionDao
    abstract fun dividaDao(): DividaDao
    abstract fun metaDao(): MetaDao
    abstract fun movimentoDao(): MovimentoDao
    abstract fun limiteDao(): LimiteDao
    abstract fun contaFixaDao(): ContaFixaDao
    abstract fun desejoDao(): DesejoDao
    abstract fun configDao(): ConfigDao
    abstract fun checkinDao(): CheckinDao
    abstract fun txMotivoDao(): TxMotivoDao
    abstract fun conquistaDao(): ConquistaDao
    abstract fun nomeLembradoDao(): NomeLembradoDao

    companion object {
        /**
         * v1 -> v2: colunas de sincronização incremental e exclusão lógica. Os DEFAULTs batem com
         * @ColumnInfo(defaultValue = "0") da entidade (o Room valida isso). Nada de fallbackToDestructiveMigration:
         * apagaria os dados do casal.
         */
        val MIGRATION_1_2 = object : Migration(1, 2) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("ALTER TABLE transactions ADD COLUMN updatedAtMillis INTEGER NOT NULL DEFAULT 0")
                db.execSQL("ALTER TABLE transactions ADD COLUMN deleted INTEGER NOT NULL DEFAULT 0")
                db.execSQL("ALTER TABLE transactions ADD COLUMN syncPending INTEGER NOT NULL DEFAULT 0")
                // carimbo inicial = criação; e sobe uma única vez o que já era confirmado (o app antigo regravava tudo)
                db.execSQL("UPDATE transactions SET updatedAtMillis = createdAtMillis")
                db.execSQL("UPDATE transactions SET syncPending = 1 WHERE status = 'CONFIRMED'")
            }
        }

        /**
         * v2 -> v3: tabelas do treinador. Só cria tabelas (nenhum ALTER em transactions). O SQL é o que o Room gera
         * para as entidades de data/treinador (sem defaultValue; índice só em movimentos.alvoId): qualquer diferença
         * derruba o app na abertura com "Migration didn't properly handle".
         */
        val MIGRATION_2_3 = object : Migration(2, 3) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL(
                    "CREATE TABLE IF NOT EXISTS `dividas` (`id` TEXT NOT NULL, `nome` TEXT NOT NULL, `saldoInicialCents` INTEGER NOT NULL, `saldoBaseCents` INTEGER NOT NULL, `saldoBaseEmMillis` INTEGER NOT NULL, `jurosCentesimosPctMes` INTEGER NOT NULL, `parcelaMinCents` INTEGER NOT NULL, `diaVencimento` INTEGER NOT NULL, `criadaEmMillis` INTEGER NOT NULL, `quitadaEmMillis` INTEGER, `updatedAtMillis` INTEGER NOT NULL, `deleted` INTEGER NOT NULL, `syncPending` INTEGER NOT NULL, PRIMARY KEY(`id`))"
                )
                db.execSQL(
                    "CREATE TABLE IF NOT EXISTS `metas` (`id` TEXT NOT NULL, `nome` TEXT NOT NULL, `tipo` TEXT NOT NULL, `alvoCents` INTEGER NOT NULL, `aporteMensalCents` INTEGER NOT NULL, `prazoEpochDay` INTEGER, `criadaEmMillis` INTEGER NOT NULL, `concluidaEmMillis` INTEGER, `updatedAtMillis` INTEGER NOT NULL, `deleted` INTEGER NOT NULL, `syncPending` INTEGER NOT NULL, PRIMARY KEY(`id`))"
                )
                db.execSQL(
                    "CREATE TABLE IF NOT EXISTS `movimentos` (`id` TEXT NOT NULL, `alvoTipo` TEXT NOT NULL, `alvoId` TEXT NOT NULL, `valorCents` INTEGER NOT NULL, `quandoMillis` INTEGER NOT NULL, `pessoa` TEXT NOT NULL, `txId` TEXT, `updatedAtMillis` INTEGER NOT NULL, `deleted` INTEGER NOT NULL, `syncPending` INTEGER NOT NULL, PRIMARY KEY(`id`))"
                )
                db.execSQL(
                    "CREATE INDEX IF NOT EXISTS `index_movimentos_alvoId` ON `movimentos` (`alvoId`)"
                )
                db.execSQL(
                    "CREATE TABLE IF NOT EXISTS `limites` (`id` TEXT NOT NULL, `categoria` TEXT NOT NULL, `limiteCents` INTEGER NOT NULL, `updatedAtMillis` INTEGER NOT NULL, `deleted` INTEGER NOT NULL, `syncPending` INTEGER NOT NULL, PRIMARY KEY(`id`))"
                )
                db.execSQL(
                    "CREATE TABLE IF NOT EXISTS `contas_fixas` (`id` TEXT NOT NULL, `nome` TEXT NOT NULL, `valorCents` INTEGER NOT NULL, `diaVencimento` INTEGER NOT NULL, `categoria` TEXT NOT NULL, `ativa` INTEGER NOT NULL, `pagaMes` TEXT, `updatedAtMillis` INTEGER NOT NULL, `deleted` INTEGER NOT NULL, `syncPending` INTEGER NOT NULL, PRIMARY KEY(`id`))"
                )
                db.execSQL(
                    "CREATE TABLE IF NOT EXISTS `desejos` (`id` TEXT NOT NULL, `nome` TEXT NOT NULL, `valorCents` INTEGER NOT NULL, `criadoEmMillis` INTEGER NOT NULL, `lembrarEmMillis` INTEGER NOT NULL, `estado` TEXT NOT NULL, `decididoEmMillis` INTEGER, `pessoa` TEXT NOT NULL, `updatedAtMillis` INTEGER NOT NULL, `deleted` INTEGER NOT NULL, `syncPending` INTEGER NOT NULL, PRIMARY KEY(`id`))"
                )
                db.execSQL(
                    "CREATE TABLE IF NOT EXISTS `config_casa` (`id` TEXT NOT NULL, `valor` TEXT NOT NULL, `updatedAtMillis` INTEGER NOT NULL, `deleted` INTEGER NOT NULL, `syncPending` INTEGER NOT NULL, PRIMARY KEY(`id`))"
                )
                db.execSQL(
                    "CREATE TABLE IF NOT EXISTS `checkins` (`dia` INTEGER NOT NULL, `tipo` TEXT NOT NULL, `semGasto` INTEGER, `criadoEmMillis` INTEGER NOT NULL, PRIMARY KEY(`dia`))"
                )
                db.execSQL(
                    "CREATE TABLE IF NOT EXISTS `tx_motivos` (`txId` TEXT NOT NULL, `motivo` TEXT NOT NULL, `respondidoEmMillis` INTEGER NOT NULL, PRIMARY KEY(`txId`))"
                )
                db.execSQL(
                    "CREATE TABLE IF NOT EXISTS `conquistas` (`codigo` TEXT NOT NULL, `desbloqueadaEmMillis` INTEGER NOT NULL, `vista` INTEGER NOT NULL, PRIMARY KEY(`codigo`))"
                )
            }
        }

        /** v3 -> v4: nome original da notificação e memória de nomes (só no aparelho, não sincroniza). */
        val MIGRATION_3_4 = object : Migration(3, 4) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("ALTER TABLE `transactions` ADD COLUMN `nomeOriginal` TEXT")
                db.execSQL(
                    "CREATE TABLE IF NOT EXISTS `nomes_lembrados` (`chave` TEXT NOT NULL, `nome` TEXT NOT NULL, `categoria` TEXT NOT NULL, `atualizadoEmMillis` INTEGER NOT NULL, PRIMARY KEY(`chave`))"
                )
            }
        }

        fun create(context: Context): AppDatabase =
            Room.databaseBuilder(context.applicationContext, AppDatabase::class.java, "gastos.db")
                .addMigrations(MIGRATION_1_2, MIGRATION_2_3, MIGRATION_3_4)
                .build()
    }
}
