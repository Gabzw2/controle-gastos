# Contrato dos mascotes HD-2D

Os mascotes são sprites pixel art (HD-2D) tocados por um player 2D nativo em Jetpack Compose. Não há mais modelo 3D, SceneView nem Filament.

## Arquivos
- Sprites por skin: `app/src/main/assets/mascotes/hd2d/<especie>/<skin>/`
  - `<clipe>.png`: tira horizontal RGBA com N quadros de CEL x CEL px (CEL = 224), na ordem do tempo. Pixel art final: 1 pixel de arte = 1 pixel do bitmap.
  - `<clipe>_rim.png`: mesma geometria; máscara da luz de recorte (branco com alpha = intensidade). O app tinge com a cor da aura (dourado suave sem aura) e soma por cima do sprite (`BlendMode.Plus`).
  - `sprite.json`:
    ```json
    { "versao": 2, "cel": 224, "peY": 204, "fps": 10, "alturaPx": 118, "cabeca": [112, 76], "caixa": [20, 40, 204, 204],
      "clipes": { "idle": { "quadros": 20, "dur": 2.0, "loop": true, "lift": [0, 0, 0] } } }
    ```
    `peY` = linha do chão (y logo abaixo dos pés); `lift` = px de arte que os pés estão acima do chão em cada quadro (pulos); `alturaPx` = altura do corpo (base da sombra e da aura).
- 13 clipes: idle, feliz, acenar, triste, atencao, andar, falar, pensar, surpreso, comemorar, dormir, bravo, timido. Em loop: idle, triste, andar, falar, pensar, dormir. O sprite olha para a direita; virar para a esquerda é o app espelhando (scaleX = -1). Nenhum quadro mostra as costas. Nenhum pixel opaco a menos de 4 px das bordas.
- Catálogo `app/src/main/assets/mascotes/catalogo.json`:
  ```json
  { "especies": [ { "id": "pato", "nome": "Pato", "skins": [
      { "id": "detetive", "nome": "PatoDetetive", "sprites": "mascotes/hd2d/pato/detetive",
        "descricao": "Investiga cada centavo.", "personalidade": "detetive" } ] } ] }
  ```
  - `sprites` é opcional: se faltar vale `mascotes/hd2d/<especie>/<id>`.
  - `arquivo` é opcional e só serve de identidade da skin nas preferências (`UserPrefs.mascotFile`); se faltar vale `mascotes/<especie>_<id>.glb`. Mantenha o valor antigo para não perder a escolha dos usuários.
  - `personalidade` (string livre: "fofo", "detetive", "sombrio"...) define o tom das falas.
- Pipeline que gera os sprites: `tools/mascotes/` (fora do app).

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
- Arquivos em `app/src/main/assets/mascotes/sprites/<especie>/`: `<skin>.png` (320x320 RGBA, olhando para a direita, pés em `peY`), `<skin>_rim.png` (máscara do contorno), `<skin>_olhos.png` (só os olhos) e `<skin>.json` (`versao`, `tam`, `peY`, `caixa`, `olhos`|null, `cabecaY`, `provisorio`). O `MascotView` usa o puppet quando esse json existe (pasta deduzida de `mascotes/hd2d/<esp>/<skin>`); senão cai no player de quadros e depois no emoji.
- Código (`br.casal.gastos.mascot`, Compose puro, roda no harness JVM): `PuppetSprite` (metadados/carga; `AssetPuppetFiles` em `SpriteAssets.kt`), `PuppetRig` (malha 12x16 e deformação: pés ancorados, tronco com squash & stretch de área constante, cabeça acima de `cabecaY`, lean por cisalhamento, ondulação das bordas), `PuppetStates` (os 13 estados como curvas + `PuppetAnimator`: blend de 0,2 s, mola amortecida da cabeça, piscar), `PuppetFx` (efeitos por estado em Canvas, função do tempo), `PuppetDraw` (`drawPuppet`: drawVertices + ImageShader bilinear; olhos/pálpebra, brilho Plus, rim `drawPuppetRim(painter, cor)`).
- Ordem: chão da aura, sombra, aura traseira, efeitos de trás, corpo, pálpebra/olhos, rim (Plus, `fx.rimColor`), clarão, aura frontal, efeitos da frente. Nunca há rotação; virar = `flip` (scaleX -1).
- O `MascotClipPlayer` continua escolhendo o estado (idle, feliz, comemorar, andar, acenar, falar, pensar, surpreso, bravo, timido, triste, dormir, atencao); o ritmo da fala vem de `MascotTalk.opening`. "Remover animações": pose do idle parada, sem partículas nem piscar.
- Testes: `PuppetRigTest`, `PuppetStatesTest`.
