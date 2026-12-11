plugins {
    alias(libs.plugins.kotlin.jvm)
}

kotlin {
    // Com -PsemAndroid (máquina sem JDK 17) usa o JDK atual.
    if (!project.hasProperty("semAndroid")) jvmToolchain(17)
}

dependencies {
    testImplementation(libs.junit)
}
