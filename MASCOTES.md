# Contrato dos mascotes HD-2D

Os mascotes são sprites pixel art (HD-2D) tocados por um player 2D nativo em Jetpack Compose. Não há mais modelo 3D, SceneView nem Filament.

## Arquivos (Fase 2: 67 skins, 9 espécies)
- Puppet por skin em `app/src/main/assets/mascotes/sprites/<especie>/`: `<skin>.png` (320x320 RGBA, olhando para a direita, pés em `peY`), `<skin>_rim.png`, `<skin>_olhos.png`, `<skin>.json` e `<skin>_rig.json` (ossos, pesos, `perfil` e `voa`). Contrato do rig em `tools/mascotes/sprites/LEIAME.md`.
- Cenários por tema em `app/src/main/assets/cenarios2d/<especie>_<skin>/<ambiente>/<camada>.webp` (4 ambientes x 5 camadas); o código vem de `CenarioTemas.kt`, GERADO por `tools/cenarios2d/gerar_kotlin.py`.
- Catálogo `app/src/main/assets/mascotes/catalogo.json`, GERADO por `python3 tools/mascotes/gerar_catalogo.py`:
  ```json
  { "especies": [ { "id": "pato", "nome": "Pato", "skins": [
      { "id": "detetive", "nome": "PatoDetetive", "descricao": "Investiga cada centavo.", "personalidade": "detetive",
        "sprite": "mascotes/sprites/pato/detetive", "tema": "pato_detetive", "perfil": "bipede", "voa": true } ] } ] }
  ```
  - A chave guardada nas preferências (`UserPrefs.mascotFile`) é `<especie>_<skin>` (= o tema). Valores antigos (`mascotes/<especie>_<skin>.<ext>`) ainda são entendidos (`MascotPaths.chave`); skin inexistente (ex.: `dragao_vermelho`) cai na padrão (Pato).
  - `personalidade` (fofo, detetive, sombrio, nobre, pirata, nerd + apelidos em `MascotTips`) define o tom das falas. `perfil`/`voa` espelham o rig (`quadrupede`, `sentado`, `bipede`, `slime`, `serpente`); sem `voa` o seletor não mostra o estado Voar.
  - Aura padrão por skin: `MascotAura.PADROES` (Dragão Negro = DRACONICA:CIANO).
- Não há mais `.glb` nem `mascotes/hd2d/` (player de quadros legado: o código de `Sprite*`/`MascotClips` ficou sem assets e cai no emoji).

## App (`br.casal.gastos.mascot`)
- `MascotCatalog.load(context)` lê o catálogo; `MascotPaths` monta os caminhos dos arquivos.
- `SpriteMeta` (sprite.json e quadro por tempo), `SpriteLayout` (geometria), `MascotAnimator` (pose 2D), `MascotClipPlayer` (escolhe o clipe), `MascotController`/`MascotEvents`/`MascotTalk`/`MascotTips`: lógica pura, testada na JVM (`app/src/test/.../mascot/`).
- `SpriteDraw.kt` (`drawMascot`): desenho em Compose Canvas sem `android.*`. `SpriteAssets.kt`: leitura de assets e BitmapFactory (`inScaled = false`), único código Android do player. `MascotView`: o composable.
- Desenho: sempre `FilterQuality.None`; escala INTEIRA = a maior que cabe na área (mínimo 1; área menor que 1 quadro usa a fração que cabe); quadro centrado e alinhado ao pixel, pés em `top + peY * escala`. Ordem: chão da aura, sombra de contato (elipse que encolhe com `lift`), aura traseira, sprite, rim tingido (Plus), aura frontal.
- Pose por cima do sprite: pop de escala + fade/brilho na entrada e saída, squash & stretch no toque, espelho (`flipX`) ao arrastar na horizontal. Não existe rotação.
- Troca de clipe imediata (sem crossfade). Respeita "remover animações" (idle parado), pausa fora da tela e com o app em segundo plano. Tiras são carregadas sob demanda (idle, acenar, falar e feliz primeiro) e cortadas em fatias de até 4096 px de largura.
- Sem a pasta de sprites (ou sprite.json inválido) a tela mostra o emoji da espécie.
- `MascotAgentCard` no topo do Resumo: mascote pequeno + balão com dica baseada nos números do mês; durante a fala toca o clipe `falar`.

## Puppet 2.5D (skin = UMA ilustração animada por malha)
- Arquivos em `app/src/main/assets/mascotes/sprites/<especie>/`: `<skin>.png` (320x320 RGBA, olhando para a direita, pés em `peY`), `<skin>_rim.png` (máscara do contorno), `<skin>_olhos.png` (só os olhos) e `<skin>.json` (`versao`, `tam`, `peY`, `caixa`, `olhos`|null, `cabecaY`, `provisorio`). O `MascotView` usa o puppet (pasta vinda do catálogo); sem ele mostra o emoji da espécie.
- Código (`br.casal.gastos.mascot`, Compose puro, roda no harness JVM): `PuppetSprite` (metadados/carga; `AssetPuppetFiles` em `SpriteAssets.kt`), `PuppetRig` (malha 12x16 e deformação: pés ancorados, tronco com squash & stretch de área constante, cabeça acima de `cabecaY`, lean por cisalhamento, ondulação das bordas), `PuppetStates` (os 13 estados como curvas + `PuppetAnimator`: blend de 0,2 s, mola amortecida da cabeça, piscar), `PuppetFx` (efeitos por estado em Canvas, função do tempo), `PuppetDraw` (`drawPuppet`: drawVertices + ImageShader bilinear; olhos/pálpebra, brilho Plus, rim `drawPuppetRim(painter, cor)`).
- Ordem: chão da aura, sombra, aura traseira, efeitos de trás, corpo, pálpebra/olhos, rim (Plus, `fx.rimColor`), clarão, aura frontal, efeitos da frente. Nunca há rotação; virar = `flip` (scaleX -1).
- O `MascotClipPlayer` continua escolhendo o estado (idle, feliz, comemorar, andar, acenar, falar, pensar, surpreso, bravo, timido, triste, dormir, atencao); o ritmo da fala vem de `MascotTalk.opening`. "Remover animações": pose do idle parada, sem partículas nem piscar.
- Testes: `PuppetRigTest`, `PuppetStatesTest`.
