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
