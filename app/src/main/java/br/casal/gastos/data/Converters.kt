package br.casal.gastos.data

import androidx.room.TypeConverter
import br.casal.gastos.core.TransactionType
import br.casal.gastos.core.treinador.Motivo
import br.casal.gastos.core.treinador.TipoDia
import br.casal.gastos.data.treinador.AlvoTipo
import br.casal.gastos.data.treinador.EstadoDesejo
import br.casal.gastos.data.treinador.TipoMeta

class Converters {
    @TypeConverter
    fun typeToString(value: TransactionType): String = value.name

    @TypeConverter
    fun stringToType(value: String): TransactionType = TransactionType.valueOf(value)

    @TypeConverter
    fun statusToString(value: TxStatus): String = value.name

    @TypeConverter
    fun stringToStatus(value: String): TxStatus = TxStatus.valueOf(value)

    @TypeConverter
    fun sourceToString(value: TxSource): String = value.name

    @TypeConverter
    fun stringToSource(value: String): TxSource = TxSource.valueOf(value)

    // ---- treinador (gravados como TEXT pelo nome)

    @TypeConverter
    fun tipoMetaToString(value: TipoMeta): String = value.name

    @TypeConverter
    fun stringToTipoMeta(value: String): TipoMeta = TipoMeta.valueOf(value)

    @TypeConverter
    fun alvoTipoToString(value: AlvoTipo): String = value.name

    @TypeConverter
    fun stringToAlvoTipo(value: String): AlvoTipo = AlvoTipo.valueOf(value)

    @TypeConverter
    fun estadoDesejoToString(value: EstadoDesejo): String = value.name

    @TypeConverter
    fun stringToEstadoDesejo(value: String): EstadoDesejo = EstadoDesejo.valueOf(value)

    @TypeConverter
    fun tipoDiaToString(value: TipoDia): String = value.name

    @TypeConverter
    fun stringToTipoDia(value: String): TipoDia = TipoDia.valueOf(value)

    @TypeConverter
    fun motivoToString(value: Motivo): String = value.name

    @TypeConverter
    fun stringToMotivo(value: String): Motivo = Motivo.valueOf(value)
}
