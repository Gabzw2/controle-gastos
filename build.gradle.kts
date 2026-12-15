// O plugin Android é declarado só no :app, para que `./gradlew :core:test -PsemAndroid`
// funcione em máquinas sem Android SDK / sem acesso ao Google Maven.
// O AGP precisa estar no MESMO classloader do plugin Kotlin (que fica na raiz por causa do :core),
// senão o kotlin-android não enxerga as classes do Android (erro BaseVariant). Ele só entra no
// classpath da raiz quando o :app é incluído, para `-PsemAndroid` seguir funcionando sem o Google Maven.
buildscript {
    if (!providers.gradleProperty("semAndroid").isPresent) {
        repositories {
            google()
            mavenCentral()
        }
        dependencies {
            classpath("com.android.tools.build:gradle:${libs.versions.agp.get()}")
        }
    }
}

plugins {
    alias(libs.plugins.kotlin.jvm) apply false
    alias(libs.plugins.kotlin.android) apply false
    alias(libs.plugins.kotlin.compose) apply false
    alias(libs.plugins.ksp) apply false
}
