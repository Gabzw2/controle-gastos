# Contrato dos mascotes

Os mascotes são uma ilustração por skin, animada por malha em Jetpack Compose (puppet 2.5D). Não há modelo 3D nem player de quadros.

## Arquivos (67 skins, 9 espécies)

- Por skin, em `app/src/main/assets/mascotes/sprites/<especie>/`:
  - `<skin>.webp`: 320x320 RGBA, olhando para a direita, pés na linha `peY`;
  - `<skin>_rim.webp`: máscara da luz de contorno;
  - `<skin>_olhos.webp`: só os olhos;
  - `<skin>.json`: `versao`, `tam`, `peY`, `caixa`, `olhos` (ou null), `cabecaY`, `provisorio`;
  - `<skin>_rig.json`: ossos, pesos, `perfil` e `voa` (ver `tools/mascotes/sprites/LEIAME.md`).
- As imagens são WebP **sem perda** (o `recortar.py` já grava assim, com `exact=True`).
- Cenários por tema em `app/src/main/assets/cenarios2d/<especie>_<skin>/<ambiente>/<camada>.webp` (4 ambientes x 5 camadas). O código vem de `CenarioTemas.kt`, GERADO por `tools/cenarios2d/gerar_kotlin.py`.
- Catálogo `app/src/main/assets/mascotes/catalogo.json`, GERADO por `python3 tools/mascotes/gerar_catalogo.py`:
  ```json
  { "especies": [ { "id": "pato", "nome": "Pato", "skins": [
      { "id": "detetive", "nome": "PatoDetetive", "descricao": "Investiga cada centavo.", "personalidade": "detetive",
        "sprite": "mascotes/sprites/pato/detetive", "tema": "pato_detetive", "perfil": "bipede", "voa": true } ] } ] }
  ```
  - A chave guardada nas preferências (`UserPrefs.mascotFile`) é `<especie>_<skin>` (= o tema). Valores antigos (`mascotes/<especie>_<skin>.<ext>`) ainda são entendidos (`MascotPaths.chave`); skin inexistente cai na padrão (Pato).
  - `perfil` e `voa` espelham o rig (`quadrupede`, `sentado`, `bipede`, `slime`, `serpente`); sem `voa` o seletor não mostra o estado Voar.
  - Aura padrão por skin: `MascotAura.PADROES` (Dragão Negro = DRACONICA:CIANO).

## App (`br.casal.gastos.mascot`)

- `MascotCatalog` lê o catálogo; `MascotPaths` monta a chave e a pasta da skin.
- `PuppetSprite` (metadados e carga), `PuppetRig` e `PuppetSkin` (malha e ossos), `PuppetStates` (os estados como curvas), `PuppetFx` (efeitos) e `PuppetDraw` (desenho): Compose puro, testados na JVM. `SpriteAssets.kt` (leitura de assets, `inScaled = false`) e `PuppetMeshNativo.kt` são a parte Android.
- `MascotAnimator` (pose 2D), `MascotClipPlayer` (escolhe o estado: idle, feliz, comemorar, andar, voar, acenar, falar, pensar, surpreso, bravo, timido, triste, dormir, atencao), `MascotController`, `MascotEvents`, `MascotTalk` e `MascotTips`.
- `MascotView` é o composable. Sem os arquivos do puppet, mostra o emoji da espécie.
- Ordem do desenho: chão da aura, sombra, aura traseira, efeitos de trás, corpo, pálpebra e olhos, rim (Plus), clarão, aura frontal, efeitos da frente. Não há rotação; virar é espelhar.
- Mascote e cenário pausam fora da vista e com o app em segundo plano, desenham no máximo a cerca de 60 quadros por segundo (`RitmoQuadros`) e respeitam "remover animações".
