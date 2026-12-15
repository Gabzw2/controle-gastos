package br.casal.gastos.data

/** PRINT = lido de print (comprovante/extrato). Sobe para o Firestore como "MANUAL": as regras publicadas só aceitam os 3 antigos. */
enum class TxSource { MANUAL, NOTIFICATION, BANK_SYNC, PRINT }
