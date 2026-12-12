# Contrato dos mascotes 3D

## Arquivos
- Modelos: `app/src/main/assets/mascotes/<especie>_<skin>.glb` (glTF binário, materiais PBR embutidos, sem texturas externas).
- Catálogo: `app/src/main/assets/mascotes/catalogo.json`:
```json
{ "especies": [ { "id": "pato", "nome": "Pato", "skins": [
    { "id": "detetive", "nome": "PatoDetetive", "arquivo": "mascotes/pato_detetive.glb",
      "descricao": "Investiga cada centavo.", "personalidade": "detetive" } ] } ] }
```
- `personalidade` (string livre, ex.: "fofo", "detetive", "sombrio", "nobre", "pirata") define o tom das falas do agente.
- Gerador: `tools/mascotes/gerar_mascotes.py` (Python 3 + trimesh/numpy) recria todos os .glb e o catálogo.

## Convenções dos modelos
- Y para cima, frente olhando para +Z, base (pés) em y=0, centralizado em x=z=0, altura total ~1.0 unidade.
- Estilo vinil/"massinha" (SDF suave + cores por vértice COLOR_0, normais suaves), < 15 mil triângulos e < 400 KB por arquivo (< 500 KB depois de animado). Olhos = nós `olho_e`/`olho_d` (pivô no centro, para piscar). Boca (opcional, para o lip-sync): nó `mandibula` (pivô na dobradiça, fechado, abre girando em X até ~25°) ou, no slime, nó `boca` (escala Y 0,05 fechada / 1,0 aberta), cada um com filho `contorno_*`.
- Modelagem nova: `tools/mascotes/sdf3d.py` (veja `tools/mascotes/GUIA_SDF.md`); módulos antigos (lib3d) continuam funcionando.
- Animações: `tools/mascotes/animar_blender.py` (Blender/bpy) adiciona esqueleto e os clipes glTF `idle`, `feliz`, `acenar`, `triste`, `atencao`, `andar` e, nos modelos toon, `falar`, `pensar`, `surpreso`, `comemorar`, `dormir`, `bravo`, `timido` (veja `tools/mascotes/ANIMACOES.md`); o app toca esses clipes quando existem e usa a animação procedural como fallback.
- Designs originais (sem copiar personagens com marca registrada).

## App (`br.casal.gastos.mascot`)
- `MascotCatalog.load(context): List<MascotSpecies>` lê o JSON.
- `UserPrefs.mascotFile: String?` (padrão: primeira skin do pato).
- Tela "Mascote" (acessada em Ajustes e tocando no mascote do Resumo) com visualização 3D girando e escolha de espécie/skin.
- `MascotAgentCard` no topo do Resumo: modelo 3D pequeno animado + balão com dica baseada nos números do mês, no tom da personalidade.
