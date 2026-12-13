# Mascotes HD-2D (pixel art estilo Final Fantasy Resonance / Octopath Traveler)

Protótipo de aprovação: Psicopato e Dragão Negro. Tudo com ferramentas gratuitas (Blender como módulo `bpy`, Python, Playwright).

1. `render_passes.py` (bpy): renderiza cada quadro de cada clipe do glb em passes de dados (albedo da rampa, normal, profundidade),
   câmera ortográfica 3/4, sem antialias. Abre a mandíbula no clipe `falar` e fecha os olhos em `dormir`.
2. `pixelar.py`: passes -> pixel art. Moda de cor por bloco, 4 tons por cor com mudança de matiz, pontilhado nas transições,
   contorno escuro seletivo (cor da peça, nunca preto chapado), linhas internas por salto de profundidade, máscara de luz de recorte.
3. `diorama.py` (bpy) + `pos_fundo.py`: cenário 3D (pátio de pedra, colunas, cristal, floresta) com névoa, tilt-shift, feixes e bloom.
4. `pagina/index.html`: palco de teste em canvas (`imageSmoothingEnabled = false`, escala inteira 3x): sombra de contato,
   luz de recorte com brilho, rastro de luz e pausa de impacto nas ações, faíscas pixeladas, partículas, balão de fala.
5. `capturar.js` (Playwright): screenshots de cada personagem em cada estado, quadros para vídeo e checagem automática de
   grade de pixels (todo pixel de arte = bloco 3x3 idêntico) e de cortes na borda do quadro.

Parâmetros usados:
- Psicopato: `--cel 128 --escala 1.6667 --alvo-z 0.639`
- Dragão Negro: `--cel 128 --escala 1.771 --alvo-z 0.679`
