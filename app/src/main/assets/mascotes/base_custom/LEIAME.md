# base_custom: arte externa para o pipeline hibrido (op2)

O script `tools/mascotes/hd2d/teste_op2_hibrido.py` usa estes arquivos no lugar do desenho
procedural e aplica a mesma reducao (96x96, paleta, contorno, 2x NEAREST).

## Formato
- PNG 512x512, fundo transparente (outros tamanhos sao redimensionados para 512).
- Personagem de frente em 3/4, olhando para a DIREITA.
- Pes apoiados na linha y = 470 (centro do corpo perto de x = 240).
- Deixe margem: asas e cauda dentro do quadro, com ~10 px de folga.

## Nomes
- Imagem unica: `<especie>_<skin>.png` (ex.: `dragao_negro.png`). O script anima por
  transformacao (respiracao e pulo ancorados nos pes).
- Quadros: pasta `<especie>_<skin>/` com `<clipe>_<n>.png` (ex.: `idle_0.png`, `feliz_3.png`).
  Clipes: `idle` (8 quadros) e `feliz` (10). Se houver menos arquivos, os quadros se repetem.

Nao coloque PNG aqui sem revisar direitos de uso.

## Rodar
`python3 tools/mascotes/hd2d/teste_op2_hibrido.py --especie dragao --skin negro [--entrada DIR] [--saida DIR]`
