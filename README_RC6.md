# Genesis Lab — RC6 | A ciência nas suas mãos

Candidata de desenvolvimento baseada na RC5. Cinco estações permitem rotacionar diretamente as referências 3D; a estação ABO conserva sua interação própria de transporte da pipeta e aplicação de reagentes. O mecanismo de rotação não registra exames, observações ou decisões clínicas. Não é uma simulação física de interação molecular.

## Executar

```bash
bash iniciar.sh
# sem webcam
bash iniciar.sh --no-camera
```

Forme a família, abra Casos clínicos e chegue à etapa Mecanismo. Se o esquema ampliado estiver ativo, selecione Explorar bancada 3D. Arraste horizontalmente o palco com o mouse ou toque. Com gestos habilitados, aponte para o palco com a mão aberta, faça a pinça, mova lateralmente e abra a mão para soltar. A captura impede que uma pinça usada para girar avance a investigação enquanto estiver sobre outro controle. Use Tab até a superfície, setas esquerda/direita para girar 5 graus, Home/End para chegar aos limites, ou ↺ para zerar o deslocamento de exploração. Os botões científicos e a rotação discreta anterior permanecem disponíveis.

## Implementação e limites

- Cinco estações, nove composições geométricas manipuláveis. O eixo é vertical, limitado a -180/+180 graus; não há rotação livre em três eixos, zoom ou seleção de uma peça isolada. As referências comparadas se movem em torno de seus respectivos centros. A Nexo e a bancada permanecem fixas.
- As alterações de vista são independentes dos dados clínicos. O ângulo da exploração é preservado ao trocar entre esquema e bancada durante a mesma etapa e reiniciado ao entrar em nova etapa. O botão de restauração zera o deslocamento da exploração, sem desfazer controles científicos existentes.
- Captura de ponteiro (mouse/toque), cancelamento por perda de captura e captura gestual exclusiva. A pinça exige dois quadros abertos, dois fechados e dois abertos para liberar. A perda de rastreamento ou a troca de etapa cancela a captura.
- O redesenho solicitado pela interação é limitado por temporização de 125 ms (CPU) ou 50 ms (GPU); são intervalos-alvo, não uma medição de FPS. Não foram alterados os modelos originais nem a máquina de estados científica. A alternativa de esquema da RC5 continua disponível.

Referência de implementação: MDN Pointer Events (https://developer.mozilla.org/en-US/docs/Web/API/Pointer_events) e touch-action (https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/touch-action).

## Testes reproduzíveis

```bash
bash iniciar.sh --test
node tools/test_rc6_orbit.js
node tools/test_rc4_bench.js
node tools/test_m5_input.js
python tools/test_m2_cases.py
python tools/test_m3_cases.py
python tools/audit_mission.py
python tools/browser_rc6.py
python tools/browser_rc6_orbit.py
python tools/browser_mission.py
```

Testes de navegador exigem Playwright e Chromium no ambiente de desenvolvimento; não são novas dependências de execução. Resultados desta versão em `validation/rc6/`. O Chromium utilizou DOM real, ponte HTTP e armazenamento de teste. Os eventos de toque e mão foram simulados; não houve webcam, tela sensível ao toque física, GPU do notebook ou teste presencial. A revisão clínica humana permanece pendente. A RC6 é uma evolução de interação, não uma reconstrução cinematográfica nem uma versão final validada para exposição.
