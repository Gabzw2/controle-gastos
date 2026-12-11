# Dados dos bancos sem custo

## Decisão

O app não terá conexão paga com bancos. Os dados entram de duas formas gratuitas:

1. **Notificações dos apps dos bancos** (já implementado). O app lê as notificações de compra, Pix e transferência no próprio celular e cria lançamentos "a revisar".
2. **Lançamento manual** (já implementado).

## Por que não Open Finance

O acesso automático às contas no Brasil passa pelo Open Finance Brasil, que exige ser instituição autorizada pelo Banco Central ou contratar um agregador. Relatos de desenvolvedores de apps de finanças pessoais em 2026 citam mensalidades na casa de R$ 2,5 mil (Pluggy) a R$ 6 mil (Belvo), e mesmo intermediários mais baratos cobram por conta conectada. Isso não cabe num app de uso pessoal e gratuito.

Fontes:
- [TabNews: custos de Open Finance para app de finanças pessoais](https://www.tabnews.com.br/GuilhermeVieira/estou-desenvolvendo-um-app-de-financas-pessoais-e-nao-consigo-pagar-o-open-finance-pluggy-r2-5k-mes-belvo-r6k-mes-tecnospeed-r1-5k-de-entrada-r540)
- [TabNews: post de acompanhamento](https://tabnews.com.br/GuilhermeVieira/resolvi-o-problema-do-open-finance-caro-que-postei-aqui-achei-uma-alternativa-e-ja-esta-em-producao)
- [Belvo: Banking aggregation (Brazil)](https://developers.belvo.com/docs/ofda-introduction)

Os valores acima vêm de relatos públicos e não foram confirmados com os fornecedores.

## Próxima fase gratuita: importar extratos

Todo banco permite exportar o extrato em OFX, CSV ou PDF pelo app ou internet banking. O plano é:

- Tela "Importar extrato" que abre um arquivo OFX/CSV escolhido no celular (Storage Access Framework, sem permissão extra).
- Parser no módulo `:core`, com testes, para OFX e para o CSV dos principais bancos.
- Deduplicação contra lançamentos que já vieram das notificações (mesmo valor, tipo e data próxima).
- Lançamentos importados entram como "a revisar", com origem `TxSource.BANK_SYNC`, que já está reservada no código.
