pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "GastosCasal"

include(":core")
// O módulo :app precisa do Android SDK. Para rodar só os testes do :core sem SDK:
//   ./gradlew :core:test -PsemAndroid
if (!providers.gradleProperty("semAndroid").isPresent) {
    include(":app")
}
