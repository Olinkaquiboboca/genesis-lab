# Engenharia de gestos: primeiro medir, depois corrigir

## Hipóteses RC8
`StablePointer.feed` mistura MCP 5 e 9, escala .64, usa delta entre raw e estado filtrado para velocidade e cutoff `1.7 + min(18, 7.5*speed)`; ruído eleva cutoff. `SharedCamera` pode resetar em perda de mão/scan; snapshot expira após .5s. `Gate` e `Transfer` exigem sequência fixa de quadros com thresholds; `Advance` faz hold de joinha. `clinical-input.js` polling 60ms e timeout 900ms, ignora seq repetido; medir cadência real, não assumir 60ms como latência. A câmera e reconhecimento de placa compartilham dispositivo. Sintéticos anteriores começam em centro de alvo e ratios .6/.15/.6, então não cobrem ruído ou subamostragem. Não atribuir todos os problemas exclusivamente ao filtro.

## Plano de trabalho G1
1. Instrumentar (modo apresentador/debug opt-in) monotonic timestamps: captura, reconhecimento, publish, receive, render, intenção e commit; identificar perdas de frames/seq e backend. Não comparar relógios de Python e JS sem sincronizar offset (ping RTT ou medir segmentos e usar vídeo de teste anônimo). Separar latency-to-feedback de latency-to-commit. Não salvar landmarks/raw video, somente amostras normalizadas fictícias/consentidas e métricas agregadas. Expor overlay opcional: FPS, ratio, estado arm/hold, alvo, dropout, calibrado; desligado visitante.
2. Reproduzir em replay determinístico (seed fixa). Fases estático 2–5 s, deslocamentos, pinças rápidas/lentas, meia pinça, microtremor 0.3/1/2% normalizado, outliers, drift, dropout 1–4 quadros, seq repetido/fora de ordem, long gap, troca de pessoa/mão, cruzamento de alvos, arraste e perda. Rodar no filtro Python e no pipeline JS, 8/15/30 FPS + irregular. Não adaptar testes antigos para aceitar regressão; adicionar adversariais.
3. Compare baseline, EMA temporal e One Euro (velocidade derivada filtrada independentemente; dt monotônico, limites de cutoff e robustez a outliers); pequena histerese/zona morta quando mão estável; ganho adaptável. Calibrar parâmetro com dados, não instalar lib só por nome. Medir os trade-offs de tremor vs atraso. Suavizar cursor e ratio independentemente; não atrasar fechamentos relevantes; detectar troca de mão e inválido. Preservar último visual por janela curta proposta 100–200ms sem permitir commit; invalidar captura/armamento conforme segurança, nunca confirmar após perda. Recuperação gradual, abrir mão para rearmar. Evitar snapping a alvo distante ou vizinho; mostrar halo e alvo; tolerância apenas se alvo inequívoco.
4. Usar máquina de estados temporal com histerese, debounce adaptado a FPS, um evento por ação e feedback imediato ao adquirir/capturar. Não afrouxar threshold sem medir falsos positivos. Mouse/touch/keyboard usam mesmo IntentRouter, gesto não dispara enquanto outro modo capturou, modal suspende cena, página oculta cancela. Joinha somente avanço inequívoco; pinça escolhe e arrasta; dwell opcional para navegação não crítica, não decisão/medicação/reagente. Perda nunca confirma; drag só destino válido e release voluntário, dados intactos se cancelar.
5. Ensinar em 10–15 s dentro do projeto: alvo grande, animação de mão, feedback som/visual, botão 'usar mouse' sempre visível. Calibração breve, não obrigatória para fallback. Ajuste de conforto e sensibilidade, salvar perfil, reset seguro. Não exigir aprender todos os gestos simultaneamente.

## Matriz de aceitação proposta (ajustar com baseline, não ocultar falhas)
| Medida | Método | Alvo inicial |
|---|---|---|
| Jitter estático | p95 distância à mediana em pixels, 3 x 5s, centro e bordas | ≤6 px em 1280×720 ou melhora ≥60% com explicação se absoluto não atingido; físico + sintético separados |
| Latência cursor | step/trajetória timestamp, p50/p95 até 90% posição | p95 ≤150 ms em replay; físico medido por método explícito, alvo ≤250 ms |
| Feedback da pinça | p95 do fechamento reconhecido ao destaque | ≤100 ms no adaptador; end-to-end medir |
| Pinça real | 20 seleções intencionais (alvos em bordas, centro, tamanhos variados) | ≥18/20 sem repetir; contar tentativas falhas |
| Falso acionamento | 2 min mão parada/movendo, modal, dropout, trocar alvos | 0 commits indevidos; não apenas 0 eventos de teste ideal |
| Arraste | 10 tentativas e 5 perdas forçadas | ≥9/10 válidas; 0 drops após perda; recuperação imediata manual |
| Joinha | 10 avanços e 10 tentativas sem avanço válido | ≥9/10; 0 avanço ambíguo/involuntário |
| Câmera | com placas, mão, luz variável, notebook/TV | FPS p50/p95 intervalos, regressão de placa, cinco sessões; não inventar FPS mínimo sem baseline |

O supervisor pede ao usuário teste G1 físico com instruções curtas. Se meta falhar, itere filtro/intenção e reteste; se hardware não suportar, apresente tradeoff e fallback, não declare corrigido. Referências: One Euro Filter, MediaPipe, Xbox XAG 107/112, WCAG, no arquivo 08.

## Probes incluídos no handoff
`python3 handoff/scripts/probe_input.py` mede estática com seed 812 em 8/15/30 fps, 0,3/1/2% de ruído independente por eixo, p95 radial e amplitude horizontal; a latência de step é somente tempo amostrado do filtro a partir do primeiro quadro de movimento. `node handoff/scripts/probe_pinch.js` reproduz seis cenários da máquina Gate. Resultados brutos em `evidence/baseline/probe-*.json`. Não equivalem a reconhecimento de mãos nem passagem de G1. O agente deve estender esses probes ou criar harness para a nova interface, mantendo comparação e parâmetros.
