# Plano de QA, release e apresentação

## Evidência de base
A RC8 original declarou 119 Python, 26/18/23/29/142 checks JS, seis percursos com quadros sintéticos, 60 layout compactos, 8 centro, 7 calibração, 40+48 missão core. Relatório e JSON originais em `reference/history/` são históricos, não aprovação. Neste handoff reexecutei `bash iniciar.sh --test` e cinco suítes JS, logs em `evidence/baseline/`. Não reexecutei navegador/gestos físicos/áudio. O ambiente local de preparação não possui CLI Codex nem Graphify no PATH; validar no notebook. Os scripts Playwright históricos utilizam HTML injetado e ponte HTTP, não substituem HTTP nativo, CSP, storage, autoplay e assets reais. Não reescrever testes só para esconder falhas.

## Comandos da base
```
bash iniciar.sh --test
node tools/test_rc71_input.js
node tools/test_rc76_calibration.js
node tools/test_rc74_voice.js
node tools/test_rc6_orbit.js
node tools/test_m5_input.js
python tools/browser_rc8_map.py
python tools/browser_rc8_gestures.py
python tools/browser_rc77_gestures.py
python tools/browser_rc73.py
python tools/browser_rc75.py
python tools/browser_rc76.py
python tools/browser_mission.py --core
```
Preparar Playwright/Chromium/Firefox somente com autorização; scripts históricos usam `/usr/bin/chromium`. Criar testes nativos no browser com servidor localhost (porta exclusiva `bash iniciar.sh --no-camera --port 8010`) e observar console, 404, CSP, áudio, dados persistidos. Executar somente scripts relevantes em cada ciclo e suíte ampla no gate final. Adaptar seletores quando UI mudar, mantendo assertivas comportamentais e comparando base. Testar novo pipeline com hardware e sem câmera, ambos navegadores, viewport 1280x720, 1366x768, 1920x1080 e 390x844, zoom 125/150%, modo reduzido, tab/Enter/Escape, contraste, clique/gestos, rolagem não obrigatória desktop, ausência de sobreposição. Tamanho de alvo é requisito interno para gestos, não equivalência de conformidade WCAG.

## Matriz de regressão obrigatória (G3–G5)
- Inicialização, setup offline após preparação, diagnóstico, câmera inacessível, mudança de dispositivo, placas duplicadas e scan lease, duas contribuições válidas, perda de rastreamento, retomar mouse/teclado. Não abrir duas câmeras concorrentes. Testar placa/mão simultâneas conforme fluxo real.
- Gênese: 36 pares parentais catálogo, seeds fixas e aleatórias, mesmos IDs/avatares/genes ao replay, perfis iguais/diferentes. Testes de identidade adulterada, valores inválidos, origem/host e duplicata. Casos: AA/AS/SS e ferro baixo/sem evidência, coexistência e falta de pistas; todos contextos de diabetes e CYP, cinco perfis, sem indicação; G6PD com variável e referência; ABO A/B/AB/O e ausência/presença de aglutinação. Nunca inventar caso quando não há suporte.
- Navegação: centro, entrada em caso real, referências opcionais claramente marcadas, voltar, menu aberto/fechado, ajuda, erro → pista, ação repetida, recarregar, nova sessão confirmada, áudio interrompido, cancelamento sem registrar. Equivalência entre modos de input. Armazenamento não perde histórico ou troca identidade. Falhas em operação agrupada não deixam estado parcial.
- Visual e áudio: capturar cada momento com arte antes/depois, foco, estado erro, feedback, legibilidade à distância; vídeo curto da interação e avaliação por humano. Testar 100% dos cues essenciais, fonte/licença, arquivo existente, não autoplay indevido, mute e volume, sem overlap, fallback claro; escuta real em TV. Não aprovar voz por teste de API.
- Performance: medir intervalos de captura/polling/RAF, p50/p95, CPU/RSS, startup frio/quente, temperatura/fluidez com câmera+TV no notebook, cinco sessões consecutivas sem restart. Usar `/usr/bin/time`, `ps` ou recursos locais disponíveis; não inventar números. Proposta frame time p95 ≤33 ms para animações a 30fps se equipamento permitir, sem atrasar input; comparar com baseline. Se não atingir, reduzir resolução/efeitos, pre-renderizar, suspender fora de viewport, limitar loops; não remover conteúdo essencial.

## Aceite humano (não substituível por LLM)
Use `templates/human-test.md`, não capture participantes. G1: medir 20 pinças intencionais ≥18, 10 drag ≥9, 10 joinha ≥9, 0 ações involuntárias, jitter/latência com método descrito. G2: escutar 3 amostras, aprovar a voz em pt-BR, efeitos, volume e narração sem internet. G3: 6–10 voluntários leigos com autorização, não explicar controles previamente além de “vamos investigar a família virtual”; ≥80% explicam a relação com medicina personalizada com rubrica, primeira ação em ≤15s para ≥80%, caso cerca de 1–2min. Amostra pequena é evidência local, não validação estatística geral. G4: repetir pelo menos 2 tentativas por caso e colher entendimento; G5: cinco sessões e avaliação qualificada de ciência e autorização final do responsável. Qualquer troca de identidade, falsos commits, erro médico ou sessão irrecuperável é bloqueador.

## Release
Supervisor congela commit, executa suite e registra diffs, logs e falhas pendentes. Verifica manifest de ativos e licenças, `iniciar.sh` único, ZIP sem `.venv`, caches, credenciais, MCP config privado, `.git`, graph pesado e material de pessoas, mas preservando código necessário e créditos. Separar fontes editáveis e evidências. Testar extração em pasta limpa e startup local/offline com deps preparadas. Nome candidato conforme progresso, não RC final até G5 e aceite humano. Entregar instruções e rollback local (ZIP original/commit baseline). Se gate bloqueado, lista de próximos passos com prioridade. Não publicar release/deploy automaticamente. Checkpoints revisados pelo supervisor na branch autorizada são permitidos conforme `09-git-checkpoints.md`; não equivalem a uma release.

Smoke adicional nesta preparação: servidor iniciado via `iniciar.sh --no-camera`, oito rotas HTTP reais consultadas com `urllib` (inclui GLB e SFX). Resultado `evidence/baseline/http-smoke.json`. Isso prova resposta HTTP local, não renderização, áudio reproduzido ou webcam. Os probes determinísticos do filtro e Gate e o teste estrutural do runner também foram executados.
