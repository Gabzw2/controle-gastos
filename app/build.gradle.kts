plugins {
    id("com.android.application") // versão vem do classpath da raiz (build.gradle.kts)
    alias(libs.plugins.kotlin.android)
    alias(libs.plugins.kotlin.compose)
    alias(libs.plugins.ksp)
    alias(libs.plugins.google.services) apply false
}

// O Firebase só é ativado quando o arquivo app/google-services.json existir
// (baixado do console do Firebase). Sem ele o app funciona só no celular.
if (file("google-services.json").exists()) {
    apply(plugin = "com.google.gms.google-services")
}

// O Android 14 que o Robolectric usa vem pelo Gradle (com cache e novas tentativas). Baixado pelo próprio Robolectric
// durante o teste, uma falha do servidor derrubava a compilação.
val robolectricSdk: Configuration by configurations.creating
val pastaRobolectric = layout.buildDirectory.dir("robolectric")
val androidDoRobolectric = tasks.register<Sync>("androidDoRobolectric") {
    from(robolectricSdk)
    into(pastaRobolectric)
}

android {
    namespace = "br.casal.gastos"
    compileSdk = 36

    defaultConfig {
        applicationId = "br.casal.gastos"
        minSdk = 26
        targetSdk = 35
        // no CI, cada execução ganha um número novo (o Android só instala por cima se o versionCode não diminuir)
        versionCode = (System.getenv("GITHUB_RUN_NUMBER")?.toIntOrNull() ?: 1)
        versionName = "0.2.0"
        // o modelo do ML Kit traz .so por ABI: só os celulares de verdade (corta alguns MB por ABI)
        ndk {
            abiFilters += listOf("arm64-v8a", "armeabi-v7a")
        }
    }

    // Chave fixa de assinatura (segredos do GitHub Actions). Sem ela, o release usa a chave de debug da máquina.
    // Com a chave fixa, cada APK novo instala por cima do anterior sem apagar os dados.
    val keystoreArquivo = System.getenv("ASSINATURA_KEYSTORE")?.let { file(it) }?.takeIf { it.exists() }
    val keystoreSenha = System.getenv("ASSINATURA_SENHA")
    signingConfigs {
        if (keystoreArquivo != null && !keystoreSenha.isNullOrEmpty()) {
            create("fixa") {
                storeFile = keystoreArquivo
                storePassword = keystoreSenha
                keyAlias = "gastos"
                keyPassword = keystoreSenha
            }
        }
    }

    buildTypes {
        release {
            // R8: tira código e ícones não usados e otimiza o Compose (o APK de release é bem mais leve e rápido que o de debug)
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
            signingConfig = signingConfigs.findByName("fixa") ?: signingConfigs.getByName("debug")
        }
        debug {
            signingConfig = signingConfigs.findByName("fixa") ?: signingConfigs.getByName("debug")
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    buildFeatures {
        compose = true
    }
    testOptions {
        unitTests {
            isIncludeAndroidResources = true // Robolectric (banco e leitura de imagem)
            all {
                it.dependsOn(androidDoRobolectric)
                it.systemProperty("robolectric.dependency.dir", pastaRobolectric.get().asFile.path)
            }
        }
    }
}

kotlin {
    jvmToolchain(17)
}

ksp {
    arg("room.schemaLocation", "$projectDir/schemas")
}

dependencies {
    implementation(project(":core"))

    implementation(libs.androidx.core.ktx)
    implementation(libs.androidx.activity.compose)
    implementation(libs.androidx.lifecycle.runtime.compose)
    implementation(libs.androidx.lifecycle.viewmodel.compose)
    implementation(libs.androidx.navigation.compose)

    implementation(platform(libs.androidx.compose.bom))
    implementation(libs.androidx.compose.ui)
    implementation(libs.androidx.compose.ui.tooling.preview)
    implementation(libs.androidx.compose.material3)
    implementation(libs.androidx.compose.material.icons)
    debugImplementation(libs.androidx.compose.ui.tooling)

    implementation(libs.androidx.room.runtime)
    implementation(libs.androidx.room.ktx)
    ksp(libs.androidx.room.compiler)

    implementation(platform(libs.firebase.bom))
    implementation(libs.firebase.firestore)
    implementation(libs.firebase.auth)
    implementation(libs.kotlinx.coroutines.play.services) // Task.await() (Firestore e ML Kit)

    // treinador: OCR dos prints (pacote B) e lembretes (pacote C)
    implementation(libs.mlkit.text.recognition)
    implementation(libs.androidx.work.runtime.ktx)

    testImplementation(libs.junit)
    testImplementation(libs.robolectric)
    robolectricSdk(libs.robolectric.android14) { isTransitive = false }
    // o android.jar dos testes JVM só tem stubs de org.json (lançam "not mocked"); usa a implementação real
    testImplementation("org.json:json:20231013")
}
