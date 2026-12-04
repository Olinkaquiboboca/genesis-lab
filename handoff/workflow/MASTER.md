# Procedimento obrigatório do mestre — ciclos finitos

## 0. Hierarquia e estado
- Supervisor principal GPT-6.2 Sol (alto esforço se suportado). Workers GPT-6 Sol (medium; high para input/ciência). Avaliador independente GPT-6.2 Sol, não autor das mudanças. Nomes reais são IDs esperados, validar catálogo. Não usar API externa só por ser multiagente.
- `state/progress.json`: gate atual, contador de ciclo, status, backlog, bloqueio, evidências. `gates.json`: ordem e critérios, `tasks.json`: tickets. Alterar gate apenas pelo supervisor (no modo lote, runner altera metadados a partir do resultado). Relatório por ciclo em `evidence/runs/<id>/`. Nunca editar relatórios anteriores para ocultar falha.
- Limite sugerido: uma hipótese principal e até 3 ciclos de reparo por gate sem replanejamento. Se três ciclos não melhorarem a métrica, pare, compare alternativas e peça decisão. Limite 3 filhos simultâneos no notebook; um navegador pesado/Blender/câmera por vez. Nenhum filho cria outro. Não encerre processo de usuário sem autorização.

## 1. Fluxo de cada ciclo
1. Ler estado, feedback, gate, ticket; verificar diff, logs e baseline. Consultar graphify para localizar fronteiras, depois ler código real. Reproduzir defeito em condições parecidas com a mostra. Guardar antes com comando e métrica.
2. Supervisor elabora ordem de trabalho: ID, hipótese, critérios, arquivos permitidos, interfaces congeladas, ferramenta, limite, o que não fazer. Pesquisadores em paralelo somente leitura; solicitar referências com data e licença. Escolher solução com trade-offs; não implementar tudo de uma vez.
3. Delegar a implementador apropriado. Worker lê skill, cria testes que falham antes da correção (ou documenta por que não), aplica patch focado, testa, devolve resumo conforme template. Para áreas compartilhadas, esperar o dono e integrar sequencialmente; se worktrees forem úteis, criar localmente com consentimento e verificar diff, não merge automático.
4. QA reproduz, testa caso normal, borda e adversarial (ruído, FPS, perda de mão, troca de alvo, retorno/refresh, offline); abre Chromium e Firefox reais, inspeciona screenshots/traces e logs. Não aceite apenas screenshots nem testes perfeitos. Compare antes/depois sob mesmas condições.
5. Avaliador GPT-6.2 Sol recebe requisito + diff + evidências (não apenas a narrativa do worker). Procura regressões, inconsistências, lacunas científicas, falsas métricas. Se P0/P1, REWORK; se ferramenta/humano indisponível, BLOCKED/WAIT_HUMAN. Supervisor lê relatório, decide e registra justificativa. Mesmo revisor não pode homologar resultado físico por imaginação.
6. Executar regressão relevante após integração, atualizar mapa se versão/escopo mudou, guardar estado, e somente então avançar. Nenhum gate pode pular outro. A qualidade deve ser julgada por comportamento, não número de testes ou versões.

## 2. Estados
`REWORK`: há falha reproduzível com tarefa corretiva. `PASS_GATE`: evidências completas deste gate, inclusive humanas quando exigidas. `WAIT_HUMAN`: precisa de teste/escuta/revisão presencial. `BLOCKED`: infraestrutura, direitos, modelo, decisão científica ou custo. `DONE`: todos gates completos; versão final só com aprovação humana. O runner mapeia PASS_GATE final para DONE, mas não verifica ciência ou qualidade sozinho. Para qualquer gate, mantenha logs de revisão e resultados brutos, nunca marque PASS apenas por ter produzido arquivo.

## 3. Evidência e integração
Cada ticket: `reproduction.md`, `commands.log`, `before/`, `after/`, `review.md` e `result.json` (links relativos), conforme aplicável. IDs de commit ou hash do diff, runtime/viewport/browser, seeds, FPS, condições, falhas, não testado. Vídeo de browser via Playwright quando movimento importante, nenhuma gravação de pessoas. Verificação de mídia offline e licenças. Se o usuário pedir uma nova etapa, compare resultados anteriores antes de ampliar escopo.

## 4. Parada e supervisão
Nunca gastar indefinidamente em loops, nem contornar autorização de execução. Um gate de pessoa real suspende o avanço; tarefas de pesquisa independentes podem ser preparadas sem migrar o restante da UI. Se a data da mostra estiver próxima, priorize caso-piloto, controles manuais e fallback explícito em vez de prometer seis casos perfeitos. O usuário decide eventual modo reduzido; não disfarçar como aprovação.

**Importante:** limite de threads nativo não inclui o mestre (3 filhos); instruções de propriedade de arquivos não são isolamento de segurança. No modo interativo, checkpoints e limites são disciplina de execução; no modo batch, o runner limita chamadas e tempo, mas não consegue provar que modelos realmente revisaram ou que evidência humana é verdadeira. O usuário continua autoridade final.

## 5. GitHub como recuperação, não como gate
Em G0 confirme o destino e histórico segundo `handoff/docs/09-git-checkpoints.md`. O supervisor é o único responsável por revisar e enviar checkpoints ao repo autorizado, branch `codex/rc8-rebuild`. Ao fim de cada ciclo relevante, inclusive pausa humana, registre resumo sanitizado e estado, revise e faça commit de unidade coerente; use o helper de push após a decisão. Em lote o runner permanece sem push: execute checkpoint fora dele, após gravar o estado. Falha de rede deixa commit local preservado; informe pendência, não force. Não publicar releases/deploy nem merge para branch principal. Não incluir material privado, credenciais ou evidência bruta; o hash é referência de recuperação, não aprovação científica.
