---
name: genesis-orchestrate
description: Coordenar ciclo, gates, revisão independente e entrega do Genesis Lab.
---

# genesis-orchestrate

Leia handoff/workflow/MASTER.md e gates.json. Abra state/progress.json, confirme modelo, ticket e autorização. Delegue workers com paths exclusivos; no máximo três simultâneos, nenhuma escrita concorrente. Revisor GPT-6.2 Sol independente. Registre métricas antes/depois, comandos, resultados e bloqueios. Não promova gate humano sem evidência real. Use templates/decision.md e worker-report.md. Se três reparos não melhorarem, replaneje e pare. No modo batch, não altere state diretamente; retorne schema do runner.

Leia também `handoff/docs/09-git-checkpoints.md`. Supervisor controla checkpoints Git na branch autorizada; workers não fazem push. Registre estado e resumo sanitizado após cada ciclo. Em lote, checkpoint depois do runner; não alterar estado reservado nem publicar release.
