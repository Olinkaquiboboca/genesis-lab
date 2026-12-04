# Genesis Lab RC2 — investigação na mesa

Candidata técnica de desenvolvimento sobre a RC1. Não homologada presencialmente. As seis estações, os grupos ampliados de diabetes e CYP2C19 e os recursos de operação do M7 continuam disponíveis. Nenhuma regra científica ou formato de histórico foi modificado nesta revisão.

## Novidades
- Mesa de evidências compartilhada por HBB e as cinco estações expandidas. Fichas identificadas por pessoa e resultado, dois espaços de análise com atualização visual. Clicar/pinçar alterna a seleção; mouse também permite arrastar uma ficha até a mesa. Espaço/teclado opera o controle nativo. Excesso de pistas é sinalizado, não truncado silenciosamente; a máquina de estados continua responsável pela validação. A mesa é rascunho, não exame.
- Hemoglobinas: botão Girar modelos permite examinar as geometrias existentes de diferentes ângulos. A rotação não altera oxigenação, HbF, alelos ou resultados.
- ABO: visor ampliado a partir de uma evidência já registrada. Reutiliza as hemácias e agrupamentos qualitativos do renderizador CPU. Controles de aproximação e rotação; fechar retorna à amostra. O cursor gestual fica no diálogo quando aberto; joinha só pode fechar o diálogo, não acionar controles atrás dele. Se a renderização falhar, a interpretação textual permanece. Não é microscopia real nem exame adicional.
- Diabetes: observações obrigatórias permanecem; cada sinal observado pode ser revisto visualmente sem gerar novo evento.
- CYP2C19: demonstração compara ativação habitual e reduzida, sem quantificar concentrações, eficácia ou dose. G6PD: rótulo de ação contextual para comparar a proteção sob estresse oxidativo. As referências continuam separadas dos exames individuais.

## Executar
```bash
bash iniciar.sh
# alternativa sem câmera
bash iniciar.sh --no-camera
```
Forme a família e selecione Casos clínicos. No cuidado, associe as pistas à mesa; a confirmação final permanece explícita. Nos resultados ABO, selecione Ampliar amostra. O painel de operação e monitor M7 estão disponíveis (`operacao/painel.html`, `tools/monitor_m7.py`, `VALIDACAO_M7.md`).

## Testes
```bash
bash iniciar.sh --test
python tools/test_m3_cases.py
python tools/test_m2_cases.py
python tools/audit_mission.py
node tools/test_m5_input.js
node tools/test_m7_guard.js
node tools/test_m7_operator.js
python tools/audit_m6_release.py
python tools/browser_rc2.py
```
Os testes de navegador usam DOM e ponte HTTP com armazenamento simulado; não certificam webcam, WebGL, áudio presencial, persistência nativa, duração, diversão ou aprendizagem. As verificações e seus estados estão em `validation/clinical/release-rc2.json` e `browser-rc2.json`. Nenhuma dependência de execução foi acrescentada. Consulte os documentos da RC1 e M7 para detalhes científicos e de homologação.

## Limites e fundamentos
Ainda não existe ambiente 3D contínuo com Nexo fisicamente manipulando todos os instrumentos; G6PD e diabetes usam SVG, o fígado permanece uma projeção da malha existente; áudio sintetizado preservado. O visor ABO é um componente isolado, não uma transferência integral da bancada R95. A mesa reduz a carga visual, mas ainda usa alternativas explícitas e não foi avaliada com visitantes. T05 (coexistência HBB/G6PD) e a revisão humana continuam abertos. O arraste tem alternativa por clique/toque e teclado, conforme W3C WCAG 2.2 SC 2.5.7 (https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements); isso não equivale a certificação WCAG. A opção por sinalizar a associação e preservar os limites da demonstração segue a literatura de aprendizagem multimídia (https://doi.org/10.3102/00346543211052329). Não foram acrescentadas novas alegações clínicas ou fontes de saúde pessoais.
