# Guia SDF (sdf3d) para portar as espécies

Referência pronta: `especies/pato.py` (6 skins). Instalar: `pip install -r tools/mascotes/requirements.txt`.
Gerar/ver: `python3 tools/mascotes/gerar_mascotes.py --especie pato --saida /tmp/x` e
`python3 tools/mascotes/previa.py /tmp/p --especie pato --glb-dir /tmp/x [--gif]`.

## Contrato do módulo
`USA_SDF = True`, `ESPECIE`, `SKINS` (mesmos ids/nomes/descrições/personalidades de antes) e `build(m)` com `m: sdf3d.Mascote`.
Y para cima, frente +Z, olho esquerdo do personagem = +X. O export normaliza (altura 1.0, pés em y=0).

## API
- Primitivas (cada uma com `color`, `soft`): `sphere(c,r)`, `ellipsoid(c,radii,rot=)`, `capsule(a,b,r,r2=)`,
  `rounded_cone(a,b,r1,r2)`, `rounded_box(c,size,radius,rot=)`, `torus(c,R,r,rot=)`, `rounded_cylinder(c,r,h,rr)`,
  `tube(pontos,raios)`, `curve_tube(p0,p1,p2,r0,r1)`, `half_space(normal,ponto)`.
  `color` = "#hex" ou função `f(p)->(N,3)` (ex.: `vgrad`). Rotação `rot` em graus (X, Y, Z).
- Operadores: `union(a,b,...,k=)` (mistura forma e cor; `k` default = menor `soft`), `a.sub(b,k,inside=cor)`,
  `intersect(a,b,k)`, `a.offset(t)`, `a.shell(t)`, `a.move()/rotate()`, `a.mirror_x()`,
  `a.tint(região, cor, soft, amount)` (pinta onde a região toca a superfície), `a.recolor(fn)`, `Warp(a, fn)`.
  Atenção: `intersect(a,b)` e `a.sub(b)` herdam a cor de `a`.
- Builder: `m.corpo(shape, tris=7000)` (UMA malha orgânica: marching cubes ~140³, decimação, normais pela SDF, COLOR_0),
  `m.peca(nome, shape, mat=, res=, tris=)` (acessório), `m.olhos(x,y,z,r)` / `m.olho("e"|"d", pos, r, look=, layers=[(graus,cor)], base=, highlights=)`.
- Materiais: `M_VINIL, M_TECIDO, M_COURO, M_OURO, M_PRATA, M_PLASTICO, M_VIDRO` ou `material(base, alpha, metallic, roughness)`.
- Orçamento: `Mascote(budget=13800)`; o corpo mantém o pedido, as peças encolhem proporcionalmente. Meta < 15 mil tris e < 400 KB.

## Receitas
- Corpo vinil: cabeça grande fundida (`union(torso, head, k=0.13)`), asas/pés/rabo com `k` 0.03-0.05, bico com `k` 0.035.
  Detalhes pequenos com `soft` pequeno (0.01-0.02) para manter sulcos (ex.: boca entre bico sup./inf.).
- Posicionar na cabeça: função `head_pt(az, el, off)` (ponto na elipsoide da cabeça); olhos em az≈24°, el≈9°, off -0.03,
  raio ~0.06, `diverge` leve. Olho = peça separada `olho_e/olho_d` (pivô no centro, o app escala Y para piscar) com 2 brilhos.
- Bochecha: elipsoide pequena unida (`k` 0.05) + `tint` rosa com `soft` 0.03.
- Roupa: `intersect(corpo.offset(0.025), faixa_de_y, k=0.02)` + mangas = `asa.offset(0.022)` cortadas; peça separada com `M_TECIDO`.
  Gola/cinto/botões = peças próprias (botões em `M_OURO`). Nunca "bolas por cima".
- Padrões nítidos (listras, marcas, símbolos): faça PEÇA EXTRA em geometria (`intersect(padrão, roupa.offset(0.004))` com cor
  própria). Cor por vértice borra em bordas duras porque os triângulos decimados são grandes.
- Furos/relevos: `sub(esfera, k=0.003, inside="#1A1A1E")` com a esfera centrada na superfície externa (offset da casca).
- Vidro: `M_VIDRO` em disco fino (`rounded_cylinder` fino). Metais: `M_OURO`.

## Armadilhas
- `intersect`/`sub` pegam a cor do primeiro operando (marcas coloridas: coloque a região colorida primeiro).
- `union` sem `k` usa o MENOR `soft`; para fundir de verdade passe `k=` explícito.
- Peça fina (aro, disco) decima mal: o builder refaz com grade mais grossa se passar do pedido, mas prefira `res` baixo (60-80).
- Região por elipsoide para recortar máscara/roupa: use eixo enorme (ex.: `(0.22, 0.23, 3.0)`) + `half_space` para não dar a volta na cabeça.
- Offset de elipsoide é aproximado: use margens de ~0.005 e confira na prévia. Sempre olhe a prévia em 2-3 ângulos (`view`/PNG).
- Seus olhos devem estar ~30% enterrados na cabeça; senão "boiam".
