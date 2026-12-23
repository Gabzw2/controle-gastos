# Controle de Gastos do Casal

App Android para o casal acompanhar, em conjunto, os gastos e ganhos do mês. Cada celular lança o que gasta ou recebe, e o app junta tudo num resumo único por categoria e por pessoa.

## O que o app faz

- **Leitura de notificações dos bancos.** Quando um banco da lista permitida envia uma notificação de compra, Pix ou transferência, o app interpreta o texto, extrai valor, estabelecimento e banco, sugere uma categoria e cria um lançamento com status **"a revisar"**. Notificações que não são transações (propaganda, aviso de fatura, etc.) são ignoradas. Notificações repetidas com mesma conta, valor e tipo dentro de uma janela de 3 minutos geram um único lançamento.
- **Lançamento manual.** Pelo botão "Lançar" é possível registrar um gasto ou um ganho, informando valor, descrição, categoria, data e pessoa.
- **Revisão.** A aba "A revisar" mostra os lançamentos vindos de notificação, com contagem no ícone. Cada um pode ser confirmado, editado ou apagado. Só lançamentos confirmados entram no resumo e são enviados para o outro celular.
- **Resumo do mês.** A aba "Resumo" mostra o total do mês por categoria e por pessoa. A aba "Extrato" lista tudo em ordem cronológica.
- **Planejar.** A aba "Planejar" reúne contas fixas, dívidas, metas, limites por categoria, lista de desejos e conquistas.
- **Falta ligar.** Enquanto houver algo desligado (leitura das notificações, lembretes, conexão dos dois celulares, nome), o Resumo mostra um cartão com o atalho de cada um.
- **Sincronização do casal.** Os dois celulares entram na mesma "casa" por meio de um código de 10 caracteres, que vale 24 horas e só serve uma vez: um celular cria a casa e o outro digita o código. Os lançamentos confirmados aparecem nos dois aparelhos pelo Firebase.

Abas: Resumo, Extrato, Planejar, A revisar e Ajustes. Em Ajustes ficam o nome da pessoa usada nos lançamentos, a chave para ligar ou desligar a captura de notificações e o código da casa.

## Custo zero

O app foi pensado para não ter nenhum custo:

- Não há conexão paga com bancos. Os gastos entram pelas notificações dos apps dos bancos e por lançamento manual.
- O Firebase é usado no plano gratuito **Spark**, que não pede cartão de crédito. Para um casal, o volume de leituras e gravações fica muito abaixo dos limites diários desse plano. Não ative o plano Blaze (pago) nem Cloud Functions.
- Bibliotecas e recursos usados são gratuitos e de código aberto.

## Estrutura do projeto

O projeto tem dois módulos Gradle:

| Módulo | Tecnologia | Conteúdo |
|---|---|---|
| `:core` | Kotlin puro (JVM), sem Android | Modelo de dados (`TransactionType`, `BankNotification`, `ParsedTransaction`), lista de bancos (`BankApps`), leitura de valores em reais (`MoneyParser`), categorias (`CategoryGuesser`), chave de deduplicação (`NotificationDedup`) e o parser de notificações (`NotificationParser`). Os testes unitários ficam aqui. |
| `:app` | Android com Jetpack Compose (Material 3), Room e Firebase | Interface, banco local (Room), serviço de leitura de notificações (`NotificationListenerService`), sincronização com o Firestore e autenticação anônima. |

Os detalhes de interface entre os módulos estão em [CONTRATO.md](CONTRATO.md). A lógica de interpretação fica no `:core` justamente para ser testada sem emulador.

## Como abrir e rodar

Requisitos:

- Android Studio atualizado (a versão mais recente disponível). O Android Studio traz o JDK necessário; o projeto usa toolchain Java 17.
- Celular Android com **Android 8.0 (API 26)** ou superior. Este é o `minSdk`.

Passos:

1. Clone ou baixe a pasta do repositório.
2. No Android Studio, escolha **Open** e selecione a pasta `controle-gastos` (a que contém `settings.gradle.kts`).
3. Aguarde o **Gradle Sync** terminar. Na primeira vez, ele baixa dependências e pode demorar alguns minutos. Se aparecer o botão **Sync Project with Gradle Files**, clique nele.
4. Ative a depuração USB no celular (ou use o emulador) e selecione o aparelho na barra superior.
5. Clique em **Run** (ícone de play). O app é instalado e aberto.

Para instalar o app em dois celulares, repita o passo 4 em cada aparelho ou gere um APK de depuração pelo menu **Build > Build APK(s)**.

## Como ativar a leitura de notificações

O app só recebe as notificações dos bancos depois que você der a permissão de acesso a notificações.

1. Abra o app e vá em **Ajustes**.
2. Toque em **Dar permissão**. O Android abre a tela de **Acesso a notificações**.
3. Localize **Gastos do Casal** na lista e ative a chave.
4. Confirme o aviso do sistema.

**Android 13 ou superior:** quando o app é instalado fora da Google Play (por exemplo, por APK ou pelo Android Studio), o Android bloqueia a permissão por segurança e a opção **Gastos do Casal** pode não aparecer ou não ser ativável. Nesse caso:

1. Vá em **Configurações > Apps > Gastos do Casal** (o caminho pode variar conforme o fabricante).
2. Toque nos três pontos no canto superior e escolha **Permitir configurações restritas**.
3. Volte ao passo 2 acima e ative a permissão.

Sem essa permissão, o app continua funcionando normalmente para lançamentos manuais.

## Como configurar o Firebase

O Firebase é opcional para testar o app, mas necessário para sincronizar os dois celulares. **Sem o arquivo `google-services.json` o app funciona somente no celular**, sem sincronização; a aba Ajustes mostra um aviso.

1. Acesse [console.firebase.google.com](https://console.firebase.google.com) e crie um projeto novo.
2. No projeto, clique em **Adicionar app** e escolha **Android**.
3. No campo de nome do pacote, informe exatamente `br.casal.gastos`.
4. Baixe o arquivo **google-services.json** e copie-o para a pasta `app/` do projeto (ao lado de `app/build.gradle.kts`).
5. No menu lateral, abra **Build > Authentication**, clique em **Get started** e ative o provedor **Anônimo** em **Sign-in method**.
6. Abra **Build > Firestore Database**, clique em **Create database**, escolha **Modo de produção** e, na região, selecione **southamerica-east1** (São Paulo).
7. Na aba **Regras** do Firestore, substitua o conteúdo pelas regras do arquivo `docs/firestore.rules` e clique em **Publicar**.
8. Rode o app novamente no Android Studio (Sync e Run). O aviso de sincronização desaparece.

**Atualizando de uma versão anterior:** o treinador (dívidas, metas, limites, contas fixas e desejos) usa uma coleção nova, `households/{casa}/treinador`. Copie de novo o conteúdo de `docs/firestore.rules` na aba **Regras** e clique em **Publicar**. Até isso, esses dados ficam só no celular (os lançamentos continuam sincronizando normalmente) e os Ajustes mostram um aviso.

Observação: o arquivo `google-services.json` identifica o seu projeto Firebase. Ele não contém senhas, mas não deve ser publicado em repositórios públicos. Por isso ele não é versionado (verifique o `.gitignore` antes de commitar).

## Como rodar os testes do :core

Na raiz do projeto, no terminal:

```bash
./gradlew :core:test
```

Em uma máquina sem Android SDK (por exemplo, um servidor de integração contínua), rode apenas o módulo puro com:

```bash
./gradlew :core:test -PsemAndroid
```

Essa opção não inclui o módulo `:app` no build, então o plugin Android e o Google Maven não são necessários. Os testes cobrem o parser de notificações, a leitura de valores em reais, a categorização e a chave de deduplicação.

## Privacidade

- As notificações dos bancos são lidas **somente no celular** em que o app está instalado e com a permissão ativada.
- O **texto bruto** da notificação não sai do aparelho. Ele é usado para extrair valor, estabelecimento e banco, e não é enviado para a nuvem.
- Só os **lançamentos confirmados** vão para o Firestore da casa, e apenas os membros da casa (os dois celulares com o mesmo código) conseguem lê-los. As regras do Firestore limitam o acesso a esses membros.
- Lançamentos "a revisar" ficam apenas no celular que recebeu a notificação.
- Do treinador, sobem para a casa só dívidas, metas, limites, contas fixas, desejos e a renda/estratégia. Check-ins, o motivo de cada gasto (necessário, planejado, impulso) e as conquistas ficam só no seu celular.
- O texto e a imagem dos prints lidos nunca saem do aparelho.
- A autenticação é anônima: o app não pede e-mail, telefone ou senha.

## Próximos passos

- Mascotes 3D para o casal escolher como "agente" do app (modelos e bibliotecas gratuitos).
- Importar extratos OFX ou CSV exportados pelo app do banco, sem custo, com deduplicação contra os lançamentos de notificação. Detalhes em [docs/integracao-bancos.md](docs/integracao-bancos.md).
- Conferir os nomes de pacote dos bancos em `BankApps` e ajustar o parser com notificações reais de vocês.
