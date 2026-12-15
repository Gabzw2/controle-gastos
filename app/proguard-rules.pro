# Regras do R8 para o release.
# O app não usa reflexão própria (Firestore é lido campo a campo; Room e Compose trazem regras nas bibliotecas).
# Mantém nomes de arquivo/linha nos stack traces para dá para entender um crash relatado.
-keepattributes SourceFile,LineNumberTable
-renamesourcefileattribute SourceFile
