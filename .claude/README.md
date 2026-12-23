# Guias oficiais do Google usados pelo Claude neste projeto

Copiados sem alteração. O Claude só abre um guia quando o assunto aparece. São grátis e não pedem chave nem login.

| Origem | Versão | Guias |
| --- | --- | --- |
| [android/skills](https://github.com/android/skills) | `8e780ad` | anr-audit-and-fix, r8-analyzer, jetpack-compose-performance, android-intent-security, android-permissions-security, testing-setup, edge-to-edge, agp-9-upgrade |
| [firebase/agent-skills](https://github.com/firebase/agent-skills) | `6bacac6` | firebase-firestore, firestore-rules-creation, firebase-security-rules-auditor, firebase-auth-basics |

Ficam aqui, e não em `settings.json`, porque as conversas na nuvem não instalam plugins declarados no repositório, mas
carregam `.claude/skills/` ([documentação](https://code.claude.com/docs/en/claude-projects#what-threads-pick-up-from-your-repositories)).
Para atualizar, copie de novo a pasta de cada guia e troque a versão na tabela. Licenças em `licencas/`.

Regras deste projeto valem mais que os guias: custo zero, Firebase só no plano gratuito e nada é publicado no Firebase
(regras, índices) sem o dono aprovar.
