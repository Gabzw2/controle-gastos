package br.casal.gastos.data

import androidx.room.TypeConverter
import br.casal.gastos.core.TransactionType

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
}
