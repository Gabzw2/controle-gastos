# Harness JVM dos mascotes (sem Android SDK)

Roda os testes e os geradores de quadros/clipes/provas (viz/VizR4.kt e viz/Provas.kt) com o código real do app no
Compose Desktop (Skiko). Só texto: nada de binário aqui.

## Montagem
1. Copie esta pasta para `/tmp/kt_x`.
2. Crie `src/main/kotlin` com symlinks para TODOS os `.kt` de `app/src/main/java/br/casal/gastos/{mascot,cenario}`,
   menos os que usam `android.*`: `MascotView`, `SpriteAssets`, `MascotCatalog`, `CenarioAssets`, `MascotBackgroundView`.
   Inclua também `core/src/main/kotlin/br/casal/gastos/core/cenario/{RotinaCenario,EstacaoData}.kt` e `MoneyParser.kt`.
   Coloque `HarnessStubs.kt` junto (stub de `rememberReducedMotion`).
3. `src/test/kotlin`: symlinks para os testes de `app/src/test/java/br/casal/gastos/{mascot,cenario}` e `core/src/test/...`.
4. `src/viz/kotlin`: symlinks (ou cópia) de `viz/*.kt`.

## Testes
`gradle --offline test` (290 testes na rodada 4, incluindo `EstacaoIntegracaoTest`: drawMundo com cada estação, dragão em 3
posições, orçamento de partículas <= 120, fade de troca). O core também roda com `./gradlew :core:test -PsemAndroid --offline`.

## Clipes da prévia (pagina/piloto)
`gradle --offline vizClasses printVizCp` imprime o classpath (VIZCP=...). Depois:

    VIZ_PX=400 VIZ_CRF=52 VIZ_CEN=trabalho java -cp "$CP" VizR4Kt <saida> clipes

Variáveis: `VIZ_CEN` (trabalho,lazer,casa,comer,lazer_noite,sem), `VIZ_EST` (padrao,primavera,verao,outono,inverno,festas),
`VIZ_ESTADOS` (padrão: os 14 estados), `VIZ_FPS` (12), `VIZ_REFAZ` (refaz o que já existe). Um processo java por cenário
(4 CPUs). Os quadros vão para /dev/shm e o ffmpeg (libvpx-vp9) gera um webm por combinação; cada processo escreve
`manifest_<cen>.json`. Depois `python3 -I tools/mascotes/hd2d/converter_piloto.py --src <saida>` monta `pagina/piloto/`.
Parados: laço natural do estado (os 6 primeiros quadros são fundidos com a continuação, pois aura/partículas não são
periódicas). Andar/Voar: um período completo da ida e volta (mede os giros em X_MIN), laço fechado.

## Provas
`VizR4Kt <saida> folha` (6 estações x 4 ambientes), `tiras` (andar/voar atravessando o mundo), `video <seg...>` (segmentos
do vídeo em /dev/shm/r4_video; legendas e junção com ffmpeg). `folha.py` e `tira.py` (em tools/mascotes/hd2d) montam as imagens.
