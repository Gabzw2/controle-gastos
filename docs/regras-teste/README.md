# Testes das regras do Firestore

Rodam contra o emulador, sem tocar no projeto real nem gastar cota. Precisa de Java 21+ e Node 22+.

```bash
curl -o /tmp/emulador.jar https://storage.googleapis.com/firebase-preview-drop/emulator/cloud-firestore-emulator-v1.19.8.jar
java -jar /tmp/emulador.jar --host 127.0.0.1 --port 8085 &
npm install && npm test
```

`PORTA` e `REGRAS` (caminho de outro arquivo de regras) podem ser trocadas por variável de ambiente.
Campo novo em `TreinadorSync.toMap` precisa entrar em `docs/firestore.rules` e em `TIPOS`, senão a nuvem recusa a linha.
