# recortar.py

Transforma uma ilustração em fundo branco nos arquivos de sprite (`<skin>.webp`, `_rim.webp`, `_olhos.webp` (WebP sem perda), `.json`; 320x320, pés em peY).
Requer Python 3 com numpy, PIL e scipy.

```
# imagem já recortada
python3 tools/mascotes/sprites/recortar.py --imagem arte.png --especie dragao --skin negro --olhos-cor 40e0ff
# grade 2x2 (0=cima-esq, 1=cima-dir, 2=baixo-esq, 3=baixo-dir); divisões detectadas por linhas brancas, senão ao meio
python3 tools/mascotes/sprites/recortar.py --grade Images_gpt/dragoes.png --quadrante 1 --especie dragao --skin negro
```

Saída padrão: `app/src/main/assets/mascotes/sprites/<especie>/`. Prévia de checagem (preto, magenta, branco com caixa/pé/cabeça/olhos, rim, olhos, sprite+rim; 2x): `/tmp/piloto/recorte/check_<skin>.png` (mude com `--previa <pasta>`). Sempre abra a prévia.

Opções: `--espelhar` (arte olha para a esquerda), `--pe-y 300`, `--tam 320`, `--provisorio` (marca o json), `--tolerancia 26` (branco), `--sem-sombra` (remove sombra de chão cinza claro), `--olhos-cor hex` (orienta a detecção), `--olhos-caixa x0,y0,x1,y1` (força, em pixels do sprite final), `--cabeca-y N`.

Como funciona: flood-fill do branco a partir das bordas (brancos internos pequenos como dentes e brilhos ficam; buracos grandes de fundo, como dentro da curva da cauda, são removidos), ilhas pequenas removidas, erosão de 1 px + alfa suave, borda descontaminada do branco; recorte pela bbox, escala LANCZOS (alfa pré-multiplicado) para caber com 8 px de margem, pé exatamente em peY.

Limitações: halos claros de brilho (cristal da cauda, pontas das asas) são mantidos como arte; sem `--olhos-cor` a detecção ignora violeta e pega a mancha saturada maior da metade de cima, então confira a prévia; cabecaY é estimativa (menor largura entre 25% e 55% da altura).

## Rig de ossos (skinning 2D): negro_rig.json, rig_pesos.py, ver_rig.py

`app/src/main/assets/mascotes/sprites/<esp>/<skin>_rig.json` define os ossos (nome, pai, pivô; pais antes dos filhos) e as regiões (polígonos em px da imagem 320x320, ou `eixo`+`raio` para a cauda, `pena` = borrão em px, `rampa` = [r0, r1] entre o osso e o pai perto do pivô). O Kotlin (`PuppetSkin.kt`) calcula os pesos suaves ao carregar; `rig_pesos.py` é o espelho em numpy do mesmo algoritmo.

```
python3 tools/mascotes/sprites/ver_rig.py            # gera /tmp/partes/rig_regioes.png, rig_pesos.png, rig_folha.png
```
Abra os PNGs (regiões + pivôs sobre a arte; cores = mistura dos pesos; um mapa por osso). Regiões devem passar alguns px da silhueta (para as bordas ficarem 100% do osso). Sem `<skin>_rig.json` o player cai na deformação antiga por altura.
