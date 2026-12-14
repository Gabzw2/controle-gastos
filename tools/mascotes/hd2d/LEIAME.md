> **Legado (Fase 2):** o pipeline Blender -> tiras de quadros abaixo foi substituido pelo puppet 2.5D (`app/src/main/assets/mascotes/sprites/<esp>/<skin>*`,
> ver `tools/mascotes/sprites/LEIAME.md`). Os `.glb` e a pasta `assets/mascotes/hd2d/` foram removidos do app; os scripts ficam so como referencia
> historica (a entrada glb nao existe mais). A pasta `pagina/` continua: `piloto.html` (Dragao Negro) e `galeria.html` (67 skins, ver `gerar_galeria.py`).

# Mascotes HD-2D (pixel art estilo Octopath Traveler / Final Fantasy Resonance, personagens de RPG de ação)

Pipeline gratuito: Blender como módulo `bpy` (`/tmp/bvenv/bin/python`), Python (numpy, Pillow, scipy), Playwright.
Entrada: os glbs toon de `app/src/main/assets/mascotes/`. Saída: sprites do contrato (CEL 224) em
`app/src/main/assets/mascotes/hd2d/<especie>/<skin>/`.

## Uso rápido

```
python3 tools/mascotes/hd2d/gerar_hd2d.py app/src/main/assets/mascotes/pato_psicopato.glb app/src/main/assets/mascotes/dragao_negro.glb
python3 tools/mascotes/hd2d/gerar_hd2d.py --especie dragao --skin negro -j 3 --clipes idle,falar   # teste rápido
python3 tools/mascotes/hd2d/validar_hd2d.py app/src/main/assets/mascotes/hd2d/dragao/negro          # checagem do contrato
SAIDA=/tmp/hd2d/capturas node tools/mascotes/hd2d/capturar.js                                      # screenshots da página de teste
```

`-j N` roda N processos Blender (cada um com um grupo de clipes) e N processos no pixelar; padrão 1. Intermediários em
`/tmp/hd2d_work/<especie>_<skin>/` (passes, logs, `relatorio.json`). Nunca é preciso passar `--escala`.

## Contrato (resumo)

Pasta por skin: `<clipe>.png` (tira de quadros 192x192), `<clipe>_rim.png` (máscara da luz de recorte: branco com alfa = intensidade),
`sprite.json` (`versao 2`, `cel 192`, `peY 204`, `fps`, `alturaPx`, `cabeca [x,y]`, por clipe: `quadros`, `dur`, `loop`, `lift[]`).
13 clipes: idle, feliz, acenar, triste, atencao, andar, falar, pensar, surpreso, comemorar, dormir, bravo, timido. Personagem sempre
em 3/4 virado para a DIREITA (o app espelha). Pés em y = peY nos quadros sem pulo; pulos registrados em `lift` (px acima do chão).
Nenhum pixel opaco a menos de 4 px da borda. Sem sombra de contato no sprite (o app desenha a elipse em peY, encolhendo com o lift).
Piscada embutida no idle (2 quadros), boca abrindo e fechando no falar, olhos fechados no dormir.

## Etapas

1. `render_passes.py` (bpy): câmera ortográfica 3/4, sem antialias. Por quadro: albedo da rampa, normal de câmera + id de material
   (classe: metal, escamas, tecido, olho, gema, misto, gel, pelagem; definido por nome do objeto e por `especies_hd2d.json`),
   profundidade e oclusão ambiental (Cycles, 16x4 amostras, 2 px por pixel de arte). Contornos `contorno_*` ocultos.
   **Escala automática**: `especies_hd2d.json` dá a altura-alvo do CORPO por espécie (px); a altura é medida na faixa central
   (quartis 25-75 em x) da silhueta do quadro 0 do idle, então asas e caudas não encolhem o personagem. Antes de renderizar,
   varre todos os quadros de todos os clipes (só geometria) e, se algum pulo/asa passar da margem de 4 px, reduz a escala o mínimo
   necessário e avisa (`reducao` no meta.json/relatório). O `lift` por quadro vem do ponto mais baixo da malha em relação ao idle.
2. `pixelar.py`: passes -> pixel art. Paleta de 7 tons por (cor, classe) em HSV: sombra esfria de leve (matiz até ~26° rumo ao azul pelo caminho
   mais curto; laranja/amarelo escurecem rumo ao vermelho-tijolo, vermelhos quase param, neutros ganham só um azul-acinzentado), luz esquenta até ~9°. Luz principal de cima/frente-esquerda, AO
   escurecendo dobras, rim intenso do lado direito/atrás (também sobe 1 tom no sprite e vai inteiro em `_rim.png`), especular
   nítido (1-2 px) em metal/olhos/gemas/gel/escamas. Dithering Bayer só em metais, escamas e tecidos e só na faixa de transição.
   Contorno de 1 px com o tom escuro da própria cor (mais claro do lado da luz, quase preto onde a cor já é escura), linhas internas
   por salto de profundidade e fitas de tinta, limpeza de órfãos/buracos/tons isolados, pés em peY nos quadros sem pulo.
3. `gerar_hd2d.py`: orquestra tudo para uma lista de glbs e valida com `validar_hd2d.py` (margens e pés).
4. `diorama.py` (bpy) + `pos_fundo.py`: cenário 3D pré-renderizado (pátio, colunas, cristal, floresta) com névoa, tilt-shift e bloom.
5. `pagina/index.html`: palco Canvas 2D 1280x720 (`imageSmoothingEnabled = false`, escala inteira 2x do CEL 224), lê `pagina/hd2d/...`
   (link para os assets do app) e sprite.json v2: sombra de contato que encolhe com o lift, rim tingido e com brilho, rastro de luz
   e pausa de impacto nas ações, faíscas, partículas, balão de fala. `pagina/spr3/` guarda o protótipo antigo (128 px, 4 tons) para comparação.
6. `capturar.js` (Playwright, sobe o próprio servidor): screenshots por personagem e estado, quadros para vídeo e checagem de grade
   de pixels (todo pixel de arte = bloco 2x2 idêntico) e de cortes na borda.

## Ajustes

- Altura do corpo por espécie e palavras que definem a classe de material: `especies_hd2d.json`.
- Direção das luzes, limiares de especular e paleta: constantes no topo de `pixelar.py` (`L`, `RIMDIR`, `paleta`).
- Limitação conhecida: o clipe `feliz` do modelo faz um giro que mostra as costas em alguns quadros (vem da animação do glb, o pipeline não altera a pose).
