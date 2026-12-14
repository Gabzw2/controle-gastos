package android.content.res

import java.io.File
import java.io.InputStream

class AssetManager(private val raiz: File) {
    fun open(path: String): InputStream = File(raiz, path).inputStream()
}
