plugins { kotlin("jvm") version "2.2.21"; kotlin("plugin.compose") version "2.2.21" }
repositories { mavenCentral() }
dependencies {
    implementation("org.jetbrains.compose.ui:ui-graphics-desktop:1.6.11")
    implementation("org.jetbrains.compose.ui:ui-geometry-desktop:1.6.11")
    implementation("org.jetbrains.compose.ui:ui-unit-desktop:1.6.11")
    implementation("org.jetbrains.compose.runtime:runtime-desktop:1.6.11")
    implementation("org.jetbrains.compose.foundation:foundation-desktop:1.6.11")
    implementation("org.jetbrains.compose.collection-internal:collection-desktop:1.6.0-beta02")
    runtimeOnly("org.jetbrains.skiko:skiko-awt-runtime-linux-x64:0.8.4")
    testImplementation("junit:junit:4.13.2")
}
configurations.all { exclude(group = "androidx.collection"); exclude(group = "androidx.annotation") }
tasks.test { useJUnit() }
// lifecycle do Google Maven (bloqueado): só o runtime de testes sem composição, que não precisa dele
configurations.matching { it.name.endsWith("RuntimeClasspath") }.all { exclude(group = "androidx.lifecycle") }

// harness visual: desenha com o código REAL (drawMascot + AuraFx) em PNG
sourceSets {
    create("viz") {
        compileClasspath += sourceSets["main"].output
        runtimeClasspath += sourceSets["main"].output
    }
}
configurations["vizImplementation"].extendsFrom(configurations["implementation"])
configurations["vizRuntimeOnly"].extendsFrom(configurations["runtimeOnly"])
tasks.register<JavaExec>("viz") {
    classpath = sourceSets["viz"].runtimeClasspath
    mainClass.set("VizR4Kt")
    args = listOf(System.getProperty("vizOut") ?: "/tmp/piloto/mundo/quadros", System.getProperty("vizMode") ?: "mundo")
}
tasks.register("printVizCp") { doLast { println("VIZCP=" + sourceSets["viz"].runtimeClasspath.asPath) } }
