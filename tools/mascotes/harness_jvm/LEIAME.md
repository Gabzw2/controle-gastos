# Harness JVM dos mascotes (sem Android SDK)

Roda os testes e os geradores de quadros/clipes/provas (viz/VizR4.kt e viz/Provas.kt) com o código real do app no
Compose Desktop (Skiko). Só texto: nada de binário aqui.

## Montagem
1. Copie esta pasta para `/tmp/kt_x`.
2. Crie `src/main/kotlin` com symlinks para TODOS os `.kt` de `app/src/main/java/br/casal/gastos/{mascot,cenario}`,
   menos os que usam `android.*`: `MascotView`, `SpriteAssets`, `CenarioAssets`, `MascotBackgroundView`. O `MascotCatalog` (e o `CenarioTemas.kt` gerado) entram: os stubs `AndroidStubs*.kt` desta pasta emulam `org.json` (sobre o MiniJson do app) e `android.content.Context/AssetManager` (leem app/src/main/assets).
   Inclua também `core/src/main/kotlin/br/casal/gastos/core/cenario/{RotinaCenario,EstacaoData}.kt` e `MoneyParser.kt`.
   Coloque `HarnessStubs.kt` junto (stub de `rememberReducedMotion`).
3. `src/test/kotlin`: symlinks para os testes de `app/src/test/java/br/casal/gastos/{mascot,cenario}` e `core/src/test/...`.
4. `src/viz/kotlin`: symlinks (ou cópia) de `viz/*.kt`.

## Testes
`gradle --offline test` (325 na Fase 2, incluindo `CatalogoSkinsTest`: 67 skins, arquivos do puppet e dos 4 ambientes x 5 camadas de cada tema, aura padrao de todas, sem resquicio de .glb/SceneView; 290 na rodada 4, incluindo `EstacaoIntegracaoTest`: drawMundo com cada estação, dragão em 3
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

## Fase 2: as 67 skins (viz/VizFase2.kt)
Depende de `VizR4.kt` (render, bmp, DiskPuppetFiles). Cada skin usa o cenario do tema dela (webp), o perfil de movimento do rig e a aura padrao.

    java -cp "$CP" VizFase2Kt catalogo <saida.png> [cell]           # 67 skins paradas, cada uma no seu Lazer, com nome
    java -cp "$CP" VizFase2Kt cenarios <especie> <saida.png> [cell] # 4 ambientes por skin, andando (meio do passo)
    java -cp "$CP" VizFase2Kt video <pasta> <parte> <partes>        # segmentos mp4 960x960 (4 processos: partes=4, parte 0..3); depois
                                                                    # ffmpeg -f concat -c copy (e, opcional, -crf 26 para ~50 MB)
    java -cp "$CP" VizFase2Kt quadro <saida.png> <esp/skin> <amb> <estado> <seg> [estacao] [px]
    java -cp "$CP" VizFase2Kt clipe <saida.webm> <esp/skin> <amb> <seg> <fps> <px>   # clipe da galeria (andar [+ voar]), vp9

Galeria: `VizFase2Kt clipe tools/mascotes/hd2d/pagina/galeria/<esp>_<skin>.webm <esp>/<skin> lazer 4 12 320` para cada skin e depois
`python3 tools/mascotes/hd2d/gerar_galeria.py` (miniaturas webp dos 4 ambientes + `pagina/galeria.html` a partir de `galeria_modelo.html`).
Catalogo: `python3 tools/mascotes/gerar_catalogo.py`. Kotlin dos cenarios: `python3 tools/cenarios2d/gerar_kotlin.py`.
