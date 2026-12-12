# Cenários dos mascotes (fundos 3D toon animados)

Cada mascote vive em 3 lugares, trocados por horário que cada usuário escolhe no app:

| lugar | arquivo | quem usa |
|---|---|---|
| **escritório** (trabalho, com computador) | `escritorio.glb` | todos |
| **casa** (descanso, cama) | `casa.glb` | todos |
| **lazer** (combina com a VARIAÇÃO do mascote) | `lazer_<especie>_<skin>.glb` | só aquela skin (ex.: `lazer_pato_pirata.glb` = navio pirata) |

Mais os **pacotes sazonais** `sazonal_<evento>.glb` (Natal, Ano Novo, Carnaval, Páscoa, Namorados, Festa Junina,
Halloween...) que o app pendura nas âncoras de QUALQUER cenário durante o evento.

Os glbs vão para `app/src/main/assets/cenarios/`. Estilo = o mesmo dos mascotes (`tools/mascotes/toon/LEIAME.md`):
cel shading "baked" em UV (faixas nítidas), contorno preto por inverted hull, materiais unlit.

## Como rodar

```
/tmp/bvenv/bin/python tools/cenarios/escritorio.py -o /tmp/cenarios/escritorio.glb
/tmp/bvenv/bin/python tools/cenarios/previa_cenario.py /tmp/cenarios/escritorio.glb -o /tmp/prev/esc.png \
    --mascote app/src/main/assets/mascotes/pato_psicopato.glb [--periodo dia|tarde|noite] [--quadro 60] \
    [--gif 24 --tam 300] [--aspecto 0.75] [--deco /tmp/cenarios/sazonal_natal.glb]
/tmp/bvenv/bin/python tools/cenarios/gerar_cenarios.py            # todos -> app/src/main/assets/cenarios/
```
`kit.py` tem tudo (veja as docstrings). `escritorio.py` é o EXEMPLO de referência: copie a estrutura.
Blender como módulo: `/tmp/bvenv` (`python3.13 -m venv /tmp/bvenv && /tmp/bvenv/bin/pip install bpy pillow`).

## Regras de layout (obrigatórias)

- Coordenadas glTF: x direita, y cima, z para a câmera. **Chão em y=0.** Mascote (altura 1,0) em pé na origem.
- **Área do mascote livre**: nada em x∈[-0,75; 0,75] × z∈[-0,6; 0,8] abaixo de y=1,25 (pode haver tapete/chão).
- Câmera do app (`kit.CAMERA`): pos (0; 1,30; 3,20) olhando (0; 0,80; 0), lente 28 mm, sensor vertical 24 mm.
  O app mostra de retrato (0,75) a largo (1,8). Visível no fundo (z≈-1,6): x de ±1,5 (retrato) a ±3,7 (largo),
  y de ~-0,3 a ~2,8. No retrato só o centro aparece: ponha o que é **importante para o tema perto do centro**
  (x∈[-1,5; 1,5]) e preencha as laterais até x=±4,5 para o modo largo não mostrar vazio.
- Fundo: parede/horizonte em z≈-1,6 a -3 (pode ter planos mais distantes até z=-8 para céu/montanhas).
  Chão até z=+2,2. Nada precisa existir atrás da câmera.
- Escala de "brinquedo": móveis no tamanho do mascote (mesa ~0,58 de altura, cadeira ~0,35 de assento).
- Orçamento por glb: **≤ 700 KB e ≤ 45 mil triângulos** (escritório/casa: 1,0 MB / 60 mil). `exportar()` erra acima
  do limite que você passar (`c.exportar(saida, max_kb=700, max_tris=45000)`). Use `segs` baixos em peças pequenas.

## Períodos do dia (dia / tarde / noite)

O app mostra só um dos nós `periodo_dia|periodo_tarde|periodo_noite` (grupos com `periodo=`) e multiplica a cor do
material `toon` por uma tinta (tarde ≈ laranja, noite ≈ azul escuro). O material `toon_luz` (peças com `luz=True`:
céu, sol, lua, estrelas, telas, lâmpadas, fogo, cristais brilhando, neon) NÃO escurece.
- Todo cenário com céu/janela precisa dos 3 períodos (céu, astros, luzes que acendem à noite).
- À noite coloque coisas que brilham (janelas acesas, lanternas, vaga-lumes, estrelas piscando) como `luz=True`
  dentro do grupo `periodo="noite"` (ou fora dele, se valem para os três).

## Animação ("capriche": o usuário pediu MUITA animação e detalhe)

Um clipe único "loop" de 240 quadros (10 s, 24 fps) que se repete. Tudo tem de fechar em 240 (períodos 240, 120,
80, 60, 48, 40, 30, 24...). Ferramentas do kit: `girar`, `oscilar`, `oscilar_multi`, `chaves`, `chaves_multi`
(com `("vis","xyz")` para aparecer/sumir), `piscar`. Pivô do grupo = ponto de giro.
Meta por cenário: **pelo menos 12 grupos animados**, de três tipos:
1. ambiente contínuo (água/ondas, nuvens, folhas, bandeiras, fogo, fumaça, vaga-lumes, estrelas piscando);
2. objetos com "vida" (algo que pula, gira, pisca, abre e fecha, um bichinho que passa);
3. pelo menos 2 "eventos" com timing (algo acontece num momento do loop: moeda pula, peixe salta, raio cai,
   porta abre, folha sai da impressora), espalhados no loop para sempre ter algo acontecendo.

## Âncoras sazonais (obrigatórias em todo cenário)

`c.ancora(nome, pos, escala)` cria `ancora_<nome>`. O pacote sazonal tem nós `deco_<nome>` desenhados em
"tamanho 1" e o app os põe na âncora com a escala dela:

| âncora | onde | deco desenhada em tamanho 1 |
|---|---|---|
| `parede` | num ponto alto e livre do fundo, virado para +z | enfeite de parede de ~1,0 x 0,6 centrado |
| `teto` | linha alta do fundo (y≈2,6-2,8), escala = meia largura do varal | varal/guirlanda de x=-1 a +1, caindo até y=-0,35 |
| `chao_e`, `chao_d` | chão livre à esquerda/direita, fora da área do mascote | objeto de chão em raio 0,3, até 0,9 de altura |
| `mesa` | em cima de uma superfície (mesa, pedra, barril, balcão) | objeto pequeno em raio 0,15, até 0,3 de altura |
| `porta` | porta/entrada/arco/tronco (centro onde vai uma guirlanda) | enfeite redondo de ~0,4 de diâmetro |

## Qualidade (checar na prévia antes de entregar)

- Prévia nos três períodos + retrato (`--aspecto 0.75`) + GIF (`--gif 24 --tam 300`) com o mascote certo
  (`app/src/main/assets/mascotes/<especie>_<skin>.glb`). Olhe as imagens.
- O tema tem de ser reconhecível de cara e combinar com a skin (cores, objetos, clima). Muitos detalhes pequenos.
- Contorno preto em toda peça visível (contorno=0 só para traços de tinta, céu, decalques planos).
- Nada atravessando nada; nada flutuando sem motivo; o mascote não pode ficar escondido.
- Arte 100% original (nada de personagens, logos ou cenários de jogos/filmes existentes).
