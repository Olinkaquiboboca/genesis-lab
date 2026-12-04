# Genesis Lab RC7.7 — Refinamento e validação

Versão de integração, ainda **não homologada** para apresentação. Base: RC7.6. Não é RC8.

- Três percursos familiares compactos (anemia diferencial, diabetes e farmacogenômica): teste ponta a ponta via quadros sintéticos de mão recebidos pelo polling, com pinça e joinha, incluindo retorno ao centro. HBB, G6PD e ABO: regressão por mouse, não um novo teste integral gestual.
- Seis miniaturas distintas; quatro novos pictogramas locais em Canvas (HBB, anemia, G6PD e ABO). São símbolos didáticos, não exames. ABO representa presença/ausência de aglutinação, não tipo sanguíneo.
- Tela de investigação mais ampla; estados visitados do progresso, enquadramento dos retratos originais, melhores rótulos das comparações de ferro e oxigenação.
- Na diabetes, partículas de glicose percorrem o canal esquemático após a interação, com resposta reduzida ou habitual. A animação dura nominalmente 450 ms, não é tempo biológico, não bloqueia o avanço, é interrompida quando o canvas desaparece ou se abre o modelo anatômico. Movimento reduzido apresenta o estado final. Nenhuma contagem é quantitativa nem específica dos irmãos.
- Roteiro de gravação atualizado com as oito falas dos casos familiares de diabetes e farmacogenômica. Não inclui nova voz neural ou humana. O ambiente não conseguiu resolver huggingface.co; Piper não está instalado. A preferência de áudio anterior e as gravações legadas foram preservadas.
- Documentação de entrada atualizada; relatórios históricos de validação são distribuídos separadamente, sem remover código, recursos científicos ou testes.

## Executar

`bash iniciar.sh` ou `bash iniciar.sh --no-camera`. A preparação inicial das dependências de visão pode precisar de conexão. Para operar offline, preparar e verificar a visão antes da mostra.

## Reproduzir

```
bash iniciar.sh --test
node tools/test_rc71_input.js
node tools/test_rc76_calibration.js
node tools/test_rc74_voice.js
node tools/test_rc6_orbit.js
python tools/browser_rc77_gestures.py
python tools/browser_rc73.py
python tools/browser_rc75.py
python tools/browser_rc75_shortcuts.py
python tools/browser_rc76.py
python tools/browser_mission.py --core
```

Os testes de navegador exigem Playwright e Chromium em `/usr/bin/chromium`, não são dependências de execução. Consulte `validation/rc77/validacao.json` para resultados reais. Protocolo presencial: `VALIDACAO_PRESENCIAL_RC7.7.md`.
