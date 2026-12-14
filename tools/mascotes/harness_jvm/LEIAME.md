# Harness JVM dos mascotes (sem Android SDK)

Roda os testes e o gerador de quadros da prévia (Viz.kt) com o código real do app no Compose Desktop.
Montagem: copie esta pasta para /tmp/kt_x, crie src/main/kotlin com symlinks para todos os .kt de
app/src/main/java/br/casal/gastos/{mascot,cenario} (menos os que usam android.*: MascotView, SpriteAssets,
MascotCatalog, CenarioAssets, MascotBackgroundView), core/.../cenario/RotinaCenario.kt e MoneyParser.kt,
coloque HarnessStubs.kt junto, src/test/kotlin com os testes, e src/viz/kotlin com viz/*.kt.
Testes: gradle --offline test. Quadros: gradle --offline viz -DvizOut=<pasta> -DvizMode=piloto (veja Viz.kt).
