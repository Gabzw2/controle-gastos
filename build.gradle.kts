// O plugin Android é declarado só no :app, para que `./gradlew :core:test -PsemAndroid`
// funcione em máquinas sem Android SDK / sem acesso ao Google Maven.
plugins {
    alias(libs.plugins.kotlin.jvm) apply false
    alias(libs.plugins.kotlin.android) apply false
    alias(libs.plugins.kotlin.compose) apply false
    alias(libs.plugins.ksp) apply false
}
