package android.content

import android.content.res.AssetManager
import java.io.File

open class Context {
    open val assets: AssetManager = AssetManager(File("/home/claude/controle-gastos/app/src/main/assets"))
    open val applicationContext: Context get() = this
}
