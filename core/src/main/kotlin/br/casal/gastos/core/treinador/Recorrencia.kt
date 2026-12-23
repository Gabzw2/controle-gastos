package br.casal.gastos.core.treinador

import java.time.YearMonth

/** O que a recorrência precisa saber de uma conta fixa. */
data class ContaRecorrente(
    val id: String,
    val nome: String,
    val valorCents: Long,
    val diaVencimento: Int,
    val categoria: String,
    val ativa: Boolean,
    val pagaMes: String?,
)

/** O que a recorrência precisa saber de um lançamento (só gastos viram conta fixa). */
data class GastoRecorrente(val txId: String, val descricao: String, val valorCents: Long, val categoria: String, val mes: YearMonth)

/**
 * "Repete todo mês" do formulário de lançamento. Não existe marca no lançamento: a recorrência é uma conta fixa, ligada
 * pelo lançamento vinculado do mês (ContaPaga) ou, nos outros meses, pelo mesmo nome.
 */
object Recorrencia {
    const val MAX_NOME = 40

    fun nomeDe(descricao: String): String = descricao.trim().take(MAX_NOME).trim()

    /** Conta deste gasto: a vinculada a ele; senão, a de mesmo nome (ativa antes de pausada, valor igual antes de diferente). */
    fun <T> contaDo(txId: String, descricao: String, valorCents: Long, contas: List<T>, ver: (T) -> ContaRecorrente): T? {
        contas.firstOrNull { ContaPaga.txIdDe(ver(it).pagaMes) == txId }?.let { return it }
        val nome = nomeDe(descricao)
        if (nome.isEmpty()) return null
        return contas.filter { ver(it).nome.trim().equals(nome, ignoreCase = true) }
            .minWithOrNull(compareBy({ !ver(it).ativa }, { ver(it).valorCents != valorCents }))
    }

    /**
     * Conta depois de salvar o gasto com a caixa marcada. Conta nova ou pausada recebe tudo do gasto. Conta já ativa só
     * muda no que a pessoa mudou agora ([antes] = gasto antes da edição, null = gasto novo) e só se o gasto é do mês
     * atual em diante: corrigir um mês antigo não muda os próximos.
     */
    fun aoMarcar(
        conta: ContaRecorrente?,
        novoId: String,
        antes: GastoRecorrente?,
        gasto: GastoRecorrente,
        dia: Int,
        mesAtual: YearMonth,
    ): ContaRecorrente {
        val nome = nomeDe(gasto.descricao)
        val base = if (conta == null || !conta.ativa) {
            ContaRecorrente(conta?.id ?: novoId, nome, gasto.valorCents, dia, gasto.categoria, true, conta?.pagaMes)
        } else if (gasto.mes < mesAtual) {
            conta.copy(diaVencimento = dia)
        } else {
            conta.copy(
                nome = if (antes == null || nomeDe(antes.descricao) != nome) nome else conta.nome,
                valorCents = if (antes?.valorCents != gasto.valorCents) gasto.valorCents else conta.valorCents,
                categoria = if (antes?.categoria != gasto.categoria) gasto.categoria else conta.categoria,
                diaVencimento = dia,
            )
        }
        // o próprio gasto é o pagamento do mês dele: a conta não pode aparecer como "falta pagar" nem ser lançada de novo
        val pagarAgora = gasto.mes >= mesAtual && !ContaPaga.pagaEm(base.pagaMes, mesAtual) && !ContaPaga.quitada(base.pagaMes, gasto.mes)
        return if (pagarAgora) base.copy(pagaMes = ContaPaga.marca(gasto.mes, gasto.txId)) else base
    }
}
