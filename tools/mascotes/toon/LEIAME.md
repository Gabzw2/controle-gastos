# Mascotes toon (cartoon 3D com contorno) por script

`construir_psicopato.py` gera `psicopato.glb` (Blender como módulo `bpy`, sem GPU); `previa_toon.py` renderiza a prévia.

    /tmp/bvenv/bin/python construir_psicopato.py -o /tmp/toon/psicopato.glb -v
    /tmp/bvenv/bin/python previa_toon.py /tmp/toon/psicopato.glb -o /tmp/toon/psicopato.png \
        --ref REF.png --comparacao /tmp/toon/comparacao.png [--cabeca]

## Técnica (funciona no Filament/glTF, sem shader custom)
1. **Modelagem** em coordenadas glTF (x dir, y cima, z frente, altura ~1). Helpers: `tubo()` (anéis elípticos ao longo
   de um caminho, com linha de paleta por trecho), `folha()` (grade aberta) e `poligonos()`; depois modificadores reais
   (Subdivision, Solidify, Bevel, Decimate) aplicados via `aplicar()`. Detalhes de superfície (lapela, camisa, gravata,
   botões) são projetados por raio sobre o corpo (`projetar`) e levantados poucos mm.
2. **Cel shading baked por UV**: cada canto de face recebe `u = (N·L+1)/2` (normal suave, só entre faces a <55°) e
   `v = linha da paleta` (= `material_index` da face). A textura `psicopato_rampa.png` (256x128, 16 linhas de 8 px) tem
   por linha 3-4 faixas (sombra funda | sombra | base | brilho). Amostragem NEAREST => faixas nítidas mesmo em malha
   baixa; uma textura serve para todas as peças. `vies=` escurece por altura (faixa de sombra na barra do casaco).
   Troque `LUZ` e `CORTES` para mudar a direção/tamanho das faixas.
3. **Contorno (inverted hull)**: `casco()` = cópia da peça deslocada ao longo da normal (0,6-1,5% da altura, por peça),
   faces invertidas, Decimate 0,3 (só a silhueta importa), material preto. Um nó `contorno_*` por grupo que se move
   junto (corpo, chapeu, faca). Não aplique `recalc_face_normals` no casco (desfaz a inversão).
4. **Unlit**: todos os materiais são nó *Background* -> o exportador escreve `KHR_materials_unlit`, `doubleSided=false`
   (backface culling padrão => só a borda do casco aparece). Conferir no json do glb (`verificar()` imprime).
   `export_normals=False` (unlit não usa), sem COLOR_0.
4b. **Boca (opcional)**: nó `mandibula` (bico/focinho, pivô na dobradiça, fechado por padrão, abre em X até ~25°) ou `boca` (slime, escala Y 0,05 fechada / 1,0 aberta), cada um com filho `contorno_mandibula`/`contorno_boca`. O `esqueleto_toon.py` os mantém rígidos na cabeça (sem pele) para o app animar o nó.
5. **Nós**: `psicopato_corpo` (malha única), `chapeu`, `faca`, `olho_e` (+X) / `olho_d` com origem no centro (piscar =
   escalar Y), `contorno_corpo/chapeu/faca`. Y para cima, frente +Z, pés em y=0, altura 1,0 (contorno incluído).

## Prévia
Cycles não tem backface culling nem lê unlit como o celular: `previa_toon.py` troca os materiais por emissão pura +
transparência nas faces de trás (emula o culling), fundo cinza-azulado, vista 3/4 e frente.

## Receita para outra espécie
1. Copie `construir_psicopato.py`, edite `PALETA` (nome -> base, sombra, funda, brilho) e a função `construir()`.
2. Corpo/cabeça = `tubo()` com raios por anel (loops) + `subdiv(ob, 1)`; peças finas = `folha()` + `solidify` + `bevel`.
3. Registre cada peça com `add(grupo, ob, espessura_contorno)`; espessura 0 = sem contorno (decalques).
4. Objetos minúsculos: faça `recalc_face_normals` em escala unitária antes de reduzir (falha por tolerância).
5. Orçamento: < 500 KB e < 20 mil tris incluindo contorno. Psicopato: ~17,8 mil tris, ~287 KB.
   Reduza com menos `segs`, `subdiv` 1 e `ratio` do Decimate do casco.
6. Rode, confira o json (`KHR_materials_unlit`, bbox y 0..1) e olhe a prévia ao lado da referência (iterar >= 4x).

## Fluxo final (todas as espécies/skins): `gerar_todos.py`
```
/tmp/bvenv/bin/python tools/mascotes/toon/gerar_todos.py [--sem-copiar] [--esp pato,gato] [--trabalho DIR]
```
Por skin: `<esp>.py` (modelo estático) -> `linhas_internas.py` (tinta) -> `esqueleto_toon.py` (animado) ->
`app/src/main/assets/mascotes/<esp>_<skin>.glb`. No fim (8 espécies) reescreve `catalogo.json` (mesmos ids/nomes;
`arquivo` aponta para o glb) e apaga glbs fora do catálogo. Até 3 processos Blender; erra se algum glb passar de 800 KB.
Tamanhos finais: 186-564 KB.

### Linhas internas (`linhas_internas.py`)
- Acha arestas entre faces de linhas de paleta diferentes, bordas abertas (barra, punhos, gola) e, nos decalques
  finos sobre outra superfície (barriga, bochechas, branco dos olhos, manchas), o contorno externo ("contato").
  Vincos por ângulo (`--vinco GRAUS`) ficam desligados por padrão: escurecem peças pequenas.
- Gera fitas pretas (largura 0,9%, 0,22% acima da superfície), cadeias suavizadas (Taubin) e simplificadas
  (Douglas-Peucker), na MESMA malha, usando a ÚLTIMA linha da rampa, pintada de preto puro. Pontos cobertos por
  outra superfície são omitidos; a silhueta continua a cargo do casco.
- `esqueleto_toon.py` separa a tinta antes da análise de pesos, dá a ela os pesos da ilha vizinha (ou o osso da peça
  rígida) e junta de volta: a tinta deforma com o esqueleto.
- Sampler forçado para NEAREST/NEAREST (9728) com clamp: o 9984 (mipmap) misturava as linhas de 8 px da rampa quando o
  mascote fica pequeno, vazando cor. `esqueleto_toon.conferir` exige esse sampler.

### Verificadores e prévias
- `verificar_penetracao.py ARQ|PASTA [-v]`: lista vértices de uma peça que ficam fora do volume que deveria cobri-la.
- `folha_toon.py PASTA -o folha.png [--mip N]`: folha por espécie (3/4 e frente a 384 px, e a 160 px de celular).
  Usada em `/tmp/toon_final/folhas/<esp>.png`.
