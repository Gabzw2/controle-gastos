# Animações dos mascotes (esqueleto + clipes glTF)

Os .glb gerados por `gerar_mascotes.py` são estáticos. O `animar_blender.py` pega esses arquivos, cria um esqueleto
chibi genérico no Blender (módulo Python `bpy`, grátis) e exporta o mesmo .glb com **6 animações glTF** com
squash & stretch, antecipação, overshoot e follow-through. O fluxo toon (`toon/esqueleto_toon.py`, abaixo) acrescenta
mais **7 clipes de expressão** (13 no total).

## Pipeline

```bash
# 1) gerar os modelos estáticos (venv normal, ver requirements.txt)
python3 tools/mascotes/gerar_mascotes.py --saida /tmp/mascotes_in            # todos; ou --especie pato

# 2) animar (venv SEPARADO com Python 3.13 e bpy)
python3.13 -m venv /tmp/bvenv && /tmp/bvenv/bin/pip install bpy pillow
/tmp/bvenv/bin/python tools/mascotes/animar_blender.py /tmp/mascotes_in -o /tmp/mascotes_anim     # pasta -> pasta
/tmp/bvenv/bin/python tools/mascotes/animar_blender.py /tmp/mascotes_in/pato_jason.glb -o /tmp/pato_jason.glb

# 3) levar para o app (sobrescreve os estáticos; o catálogo não muda)
cp /tmp/mascotes_anim/*.glb app/src/main/assets/mascotes/

# 4) prévias (GIFs, folha de contato de 8 quadros e pôster) renderizadas pelo próprio Blender (Cycles CPU)
/tmp/bvenv/bin/python tools/mascotes/previa_animacoes.py /tmp/mascotes_anim/pato_jason.glb -o /tmp/blender --gif --poster
/tmp/bvenv/bin/python tools/mascotes/previa_animacoes.py ARQ.glb -o /tmp/blender --folha --clipes feliz,idle   # rápido, para iterar
```

`bpy` 5.x só tem wheel para **Python 3.13** (PyPI). Ele fica fora do `requirements.txt` principal por isso:
o `requirements.txt` traz `bpy` condicionado a `python_version == "3.13"`; mantenha o venv do `bpy` separado do venv do
`gerar_mascotes.py`. EEVEE/Workbench precisam de GL/GPU; sem GPU o `previa_animacoes.py` usa Cycles em CPU
(~3,5 s por quadro de 384 px com 8 amostras + denoise OIDN rápido).

## O que o script faz
1. **Importa** o glb (corpo = malha única, acessórios = nós, olhos = `olho_e`/`olho_d`).
2. **Detecta pela geometria do corpo**: pescoço (mínimo de largura entre torso e cabeça), pés (dois grupos de vértices rente ao
   chão), asas/braços (lobos laterais do tronco) e rabo (ponta que sobressai para trás). Espécies sem essas partes
   simplesmente não ganham o osso (ex.: `PERFIS["slime"]` desliga pés/braços/rabo; use `--perfil` para forçar).
3. **Esqueleto**: `raiz > quadril > tronco > cabeca`, `tronco > asa_e / asa_d`, `raiz > pe_e / pe_d`, `quadril > rabo`.
4. **Skinning**: o corpo usa o "parent with automatic weights" do Blender (limitado a 4 influências; se falhar, cai em pesos por
   distância). Roupas (peças coladas no corpo: casaco, camisa, cinto, gravata...) herdam os pesos do corpo vértice a vértice
   e deformam junto. Chapéus, máscaras, cachimbo, lupa etc. ficam presos (rígidos) ao osso dominante da superfície mais próxima
   (cabeça se estiverem na altura da cabeça). Olhos ficam filhos do osso `cabeca`, mantendo os nomes `olho_e`/`olho_d`
   (o app continua piscando escalando Y deles).
5. **Clipes** (nomes exatos, viram `animations[].name` no glTF; 30 fps):

   | clipe     | duração | loop | descrição |
   |-----------|---------|------|-----------|
   | `idle`    | 2,5 s   | sim  | respira, balança a cabeça, asinhas e rabinho mexendo |
   | `feliz`   | 1,6 s   | não  | agacha (antecipação), pula com giro de 360°, asas para cima, pouso com squash e mola |
   | `acenar`  | 1,5 s   | não  | levanta a asa e balança, cabeça inclinada, volta com overshoot |
   | `triste`  | 3,0 s   | sim  | cabisbaixo, asas caídas, suspiro (inspira, segura, expira) |
   | `atencao` | 1,8 s   | não  | inclina, pulinhos e "chama" com a asa |
   | `andar`   | 1,0 s   | sim  | passinhos saltitantes, balanço do quadril, asas e pés alternados |

   Todos os clipes animam os mesmos canais de todos os ossos (necessário para o crossfade do Filament não deixar ossos
   "grudados" em poses antigas). Eixos usados nas curvas: pitch = inclinar para a frente, roll = inclinar para o lado
   esquerdo do personagem (+X), yaw = virar para a esquerda; `Pose.asa()` levanta/abaixa as asas.
6. **Exporta** glTF binário (NLA tracks -> animations), materiais PBR e cores por vértice preservados, e **compacta**:
   `COLOR_0` volta a ubyte normalizado, chaves redundantes das curvas são podadas (tolerância 0,12°/0,4 mm) e dados sem uso
   são removidos. Ao final confere nomes de nós, materiais e `COLOR_0` contra o glb de entrada e avisa se passar de 500 KB.

Pato (6 skins): 374 a 467 KB com esqueleto de 9 ossos e 6 clipes.

## No app
`MascotView` detecta modelos com o clipe `idle` e usa `MascotClipPlayer` (`MascotClips.kt`, lógica pura testada):
`idle` em loop; toque -> `feliz`; humor `SAD` -> `triste`; pendentes (humor `ATTENTION`) -> `atencao` a cada ~5-9 s;
`acenar` ao aparecer; humor `HAPPY` -> `feliz` ocasional. Troca de clipe com crossfade de 0,25 s via
`Animator.applyAnimation` + `applyCrossFade` + `updateBoneMatrices` (Filament 1.66 / SceneView 2.3.1). Entrada/saída com pop,
arrastar com inércia e piscar continuam no `MascotAnimator` (modo `skeletal`); a sombra de contato acompanha o osso `raiz`.
Modelos sem animações (ou "remover animações" do sistema) seguem o caminho procedural antigo.

### Clipes de expressão e fala no app (`MascotClips.kt`, `MascotEvents.kt`, `MascotTalk.kt`, `MascotController.kt`)
- **Fala com lip-sync** (`MascotTalk`): enquanto o balão digita, cada letra define o alvo da boca (a=1,0; o=0,8; e=0,65;
  u=0,5; i=0,4; consoante ~0,25; b/m/p, espaço e pontuação fecham) com suavização exponencial (ataque mais rápido que a
  soltura). O `MascotView` aplica em `mandibula` (rotação X, 25° no máximo, sobre a transformação de repouso do nó) ou em
  `boca` (escala Y 0,05..1,0). Durante a fala toca `falar` em loop; modelo sem `falar` segue no `idle`.
- **Eventos** (`MascotEvent` -> clipe, com substituto em modelos antigos): gasto >= R$ 500 `surpreso` (antes `atencao`),
  ganho/meta `comemorar` (antes `feliz`), saldo do mês ficou negativo `bravo` (antes `atencao`), revisão de categoria
  `pensar`, 4 toques em 3 s `timido`, 40 s sem interação `dormir` (loop; qualquer toque/fala/evento acorda; não dorme
  com humor `ATTENTION`). Telas postam em `MascotEventBus` (salvar lançamento, mudar categoria na revisão) e o card do
  Resumo consome ao voltar; o card também compara o mês assentado com o anterior (estouro/meta).
- **Tela do mascote**: seção "Testar animação" com um chip por clipe (desativado se o modelo não tem o clipe) e o botão
  "Falar" (frase no tom da personalidade, balão digitando + lip-sync). Tudo via `MascotController`.
- Testes (kotlinc + JUnit): `MascotTalkTest`, `MascotEventsTest`, `MascotClipPlayerExpressionTest`.

## Convenções para novas espécies
- Corpo em malha única chamada `corpo`; olhos `olho_e`/`olho_d`; pés em y=0, Y para cima, frente +Z (como no `MASCOTES.md`).
- Se o resultado da detecção ficar ruim, rode com `-v` (imprime pescoço/pés/braços/rabo e os ossos dominantes) e ajuste
  `PERFIS` no topo do `animar_blender.py`.
- Para novos clipes, crie uma função `clip_xxx(g, H)` que devolve um `Pose` e registre em `CLIPES`.

---

# Fluxo toon (cartoon com contorno, materiais unlit) — `toon/esqueleto_toon.py`

Os mascotes novos (`tools/mascotes/toon/<especie>.py`, veja `toon/LEIAME.md`) têm materiais `KHR_materials_unlit` com rampa
NEAREST + UVs que codificam o sombreamento, cascos `contorno_*` (inverted hull) e membros como ilhas de malha separadas.
Para eles use `esqueleto_toon.py` (o `animar_blender.py` continua sendo o do pipeline SDF antigo e fornece os clipes base).

```bash
/tmp/bvenv/bin/python tools/mascotes/toon/esqueleto_toon.py /tmp/toon_pato /tmp/toon_dragao ... -o /tmp/mascotes_anim   # (uma pasta por vez)
/tmp/bvenv/bin/python tools/mascotes/toon/esqueleto_toon.py ENTRADA/gato_mago.glb -o /tmp/gato_mago.glb -v             # -v: ilhas, juntas, ossos dominantes
# prévias (GIF 320 px / folha de N quadros), emulando o celular (emissão pura + culling): um processo Blender por vez
/tmp/bvenv/bin/python tools/mascotes/toon/previa_anim_toon.py /tmp/gato_mago.glb -o /tmp/toon_anim --gif --clipes idle,feliz
/tmp/bvenv/bin/python tools/mascotes/toon/previa_anim_toon.py /tmp/gato_mago.glb -o /tmp/toon_anim --folha 8 --tam 320
cp /tmp/mascotes_anim/*.glb app/src/main/assets/mascotes/
```

Perfil por espécie = prefixo do arquivo (`PERFIS` no topo do script; `--perfil` força; `psicopato` usa o do pato).

## Como funciona
1. **Ilhas**: vértices coincidentes são soldados (o glb divide vértices por UV) e a malha do corpo é separada em ilhas.
   Pés = ilhas baixas laterais; asas/braços = maior ilha lateral por lado (|x| >= 0,11 H); aletas (dragão) = ilha lateral
   atrás do tronco; rabo = ilha alongada atrás do tronco; orelhas = ilhas laterais pequenas na altura da cabeça.
   Pescoço = estreitamento da largura entre tronco e cabeça (só vira 1-2 ossos se for de fato um pescoço, no máx. 0,24 H).
2. **Esqueleto**: `raiz > quadril > tronco > [pescoco, pescoco2] > cabeca`, `tronco > asa_e/asa_d (+asa2_*)`,
   `tronco > aleta_e/aleta_d (+aleta2_*)`, `raiz > pe_e/pe_d`, `quadril > rabo [> rabo2]`, `cabeca > orelha_e/orelha_d`.
   Slime: `raiz > corpo > topo`. Ossos que não são achados na geometria simplesmente não existem.
3. **Pesos por posição** (sem "automatic weights": a malha tem partes sobrepostas): coluna por altura com transições
   suaves; ilhas de membro seguem o osso do membro (mistura com a coluna perto da junta); ilhas pequenas encostadas num
   membro (garras, dedos da asa) seguem o membro. Máx. 4 influências, quantizado em ubyte.
4. **Contornos**: `contorno_corpo` (e de acessórios colados no corpo) copia os pesos por proximidade da ilha do corpo mais
   próxima; contorno de acessório rígido vai para o mesmo osso do acessório (chapéu/faca/coroa -> `cabeca`; objetos na mão
   colados no braço seguem o braço). Olhos `olho_e/olho_d` filhos de `cabeca` (`topo` no slime) com nome e origem mantidos.
5. **Clipes** (mesmos nomes/durações) = clipes base do `animar_blender.py` + `adaptar()`: amplitudes por espécie, pescoço
   com atraso em cadeia (cabeça balança), rabo/ponta de asa/orelhas com follow-through (mola + inércia do pulo), braços em
   T-pose abaixados pelo ângulo de repouso (o `acenar` levanta o braço certo), aletas que batem no `feliz`,
   slime com squash & stretch exagerado e topo gelatinoso. Todos os clipes têm os mesmos canais de todos os ossos.
6. **Export**: o Blender só fornece geometria + pele + animações; **materiais, textura, sampler NEAREST e imagem da rampa
   são copiados do glb de entrada** e conferidos no fim (nós, olhos, materiais, sampler, bytes da PNG, UVs, canais).
   Pesos viram ubyte normalizado; orçamento < 600 KB (40 skins: 176-508 KB).

## No app
`MascotView` não precisa mudar para os clipes. Mudança feita: o SceneView 2.3.1 cria a `View` com tone mapper **FILMIC**,
que alteraria as cores da rampa dos materiais unlit; quando o modelo tem o nó `contorno_corpo` a view usa tone mapping
`ToneMapper.Linear`. Luz e IBL não afetam unlit (ficam, sem custo relevante); halo e sombra de contato em Compose seguem.

## Clipes de expressão (esqueleto_toon.py, 30 fps, mesmos canais em todos os ossos)

| clipe       | duração | loop | descrição |
|-------------|---------|------|-----------|
| `falar`     | 1,6 s   | sim  | gesticula com as duas asas (ênfases defasadas, com mola), cabeça balançando no ritmo da fala, corpo pulsando |
| `pensar`    | 3,2 s   | sim  | olha para cima e para o lado, cabeça inclinada, asa no "queixo" tamborilando, pé batendo |
| `surpreso`  | 1,5 s   | não  | tremor de antecipação, pulinho para trás com esticada, cabeça para trás, asas abertas, treme e assenta com overshoot |
| `comemorar` | 2,4 s   | não  | agacha, 3 pulos (o 2º com giro de 360°, o 3º bem alto com soco no ar), asas batendo, rabo balançando, pouso com mola |
| `dormir`    | 4,0 s   | sim  | respiração lenta e funda, corpo caído, cabeça que pesa e dá um "tranco" ao quase acordar |
| `bravo`     | 1,9 s   | não  | recua (antecipação), inclina para a frente encarando, treme de raiva, balança "não", dois pisões e solta o ar |
| `timido`    | 2,6 s   | não  | encolhe, vira o rosto, asinhas à frente se mexendo, balança o corpo, espia de relance e se esconde |

Convenções dos eixos nos clipes: pitch > 0 = inclinar para a frente/baixo, roll > 0 = lado +X, yaw > 0 = virar para a
esquerda; asa `raise_ > 0` levanta, `pitch < 0` leva para a frente. Slime: `falar`/`comemorar` usam o topo gelatinoso.
Para criar outro clipe: função `clip_xxx(g, H)` que devolve um `Pose`, registro em `CLIPES_NOVOS` e o nome em `CLIPES_NOMES`.

## Boca: nós `mandibula` e `boca` (contrato com os modelos)
- Espécies com bico/focinho têm o nó **`mandibula`** (pivô na dobradiça, fechado por padrão; abre girando em X até ~25°)
  com um filho **`contorno_mandibula`**. O slime tem o nó **`boca`** (escala Y 0,05 fechada, 1,0 aberta) com filho
  **`contorno_boca`**.
- `esqueleto_toon.py` (`movel()`) preserva essas peças como **rígidas no osso da cabeça** (`topo` no slime): sem skinning,
  sem fusão com o corpo, origem do nó mantida e o contorno continua filho da peça (a rotação/escala do nó leva o contorno
  junto). Se a peça não existe no glb, nada muda. Os clipes não animam esses nós: o app controla (lip-sync).

## Fluxo final toon (pipeline único)
`/tmp/bvenv/bin/python tools/mascotes/toon/gerar_todos.py` roda estático -> `linhas_internas.py` (linhas pretas internas
na mesma malha, última linha da rampa, sampler NEAREST) -> `esqueleto_toon.py` (a tinta é separada, recebe pesos da ilha
vizinha e é re-unida) -> copia para `app/src/main/assets/mascotes/` e atualiza `catalogo.json`, removendo glbs órfãos.
Orçamento < 650 KB por skin. Detalhes em `tools/mascotes/toon/LEIAME.md`.
