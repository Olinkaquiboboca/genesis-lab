# Genesis Lab — RC4 | A bancada responde

Candidata de desenvolvimento, baseada no ZIP RC3 enviado pelo autor. A RC4 integra o estado visual da demonstração ao renderizador da bancada compartilhada, sem tocar no motor genético, regras clínicas, históricos, API, modelos GLB, áudio, gestos ou inicializador. Não homologada para uso público.

## Executar

```bash
bash iniciar.sh
# sem webcam
bash iniciar.sh --no-camera
```

Forme a família, abra Casos clínicos e percorra as investigações. Não há novo gesto obrigatório, nova dependência ou download de recursos visuais. O sistema usa a mesma navegação e os mesmos controles da RC3.

## Mudanças efetivas

- **HBB:** o modelo à direita na bancada muda de forma quando a oxigenação ilustrativa muda. A transição usa nove malhas da RC3; tem duração visual de 850 ms, permite reversão a partir do valor intermediário e respeita movimento reduzido. A escala molecular troca as hemácias por símbolos de hemoglobina dispersa e polímeros; HbF também tem uma composição correspondente. Girar modelos afeta a bancada e a visualização de detalhe.
- **Diabetes:** a rotação do pâncreas afeta a bancada e os dois diagramas. Os dois cenários de sinalização e o requisito de observá-los continuam inalterados. O mecanismo de transporte GLUT4 permanece no diagrama; a bancada não simula a glicemia.
- **G6PD:** os marcadores ilustrativos de estímulo e dano aparecem e desaparecem na bancada durante a comparação. O mesmo estímulo aparece para ambas as referências; o dano adicional aparece na referência à direita. Os marcadores não são contagens, concentrações ou atividade enzimática.
- **Farmacogenômica:** a bancada passa da geometria do fígado à geometria esquemática de P2Y12 na membrana; o giro também modifica a bancada. O botão de comparação de ativação permanece no esquema funcional. Não é uma estrutura atômica experimental, cinética farmacológica ou recomendação de prescrição.
- **ABO:** a cuba direita passa de dispersa a agrupada durante o exemplo de reconhecimento. A esquerda permanece como referência dispersa. A aplicação clínica dos reagentes, o transporte de pipeta e o visor de evidências não foram modificados. Não há associação da demonstração a um resultado de paciente.
- **Anemia diferencial:** a bancada troca as referências celulares por símbolos de ferro e polímeros de HbS quando o mecanismo é comparado. Não representa morfologia obrigatória na deficiência de ferro nem causas mutuamente exclusivas.

A bancada e o painel científico agora compartilham uma única moldura, com título de escala, estado selecionado mais legível, perspectiva rasa e revisão do enquadramento do personagem. A etiqueta do estado é textual e anunciada ao mudar. No modo de movimento reduzido, a transição geométrica salta para o destino. A falha do canvas compartilhado deixa o ator individual e a explicação principal disponíveis. Os controles de teclado, mouse e gestos preexistentes permanecem; não há IK nem contato físico entre mãos e objetos.

## Implementação

- `lab/web/clinical-bench.js`: estados locais, trocas de conjuntos de malhas, transformação com relógio de renderização, validação de orçamento de índices, descarte do canvas antigo, enquadramento.
- `lab/web/clinical-stage.js`: coordenação entre controles e bancada, rótulo de referência e escala, reativação de animação de apontar.
- `lab/web/hbb-model.js` e `lab/web/case-scenes/dm2.js`: emissão explícita do estado visual nos controles existentes.
- `lab/web/case.css` e `lab/web/clinical.html`: composição da área experimental, foco e identidade RC4.

Todos os modelos originais e a API científica permanecem byte a byte iguais. As geometrias adicionais de bancada reutilizam as funções já existentes, sem baixar novos modelos. O modo P2Y12 possui maior custo: 46.304 vértices, 32.440 triângulos, ainda abaixo do limite de 65.535 vértices. Não é uma garantia de FPS no notebook.

## Reproduzir os testes

```bash
bash iniciar.sh --test
node tools/test_rc3_visual.js
node tools/test_rc4_bench.js
python tools/test_m3_cases.py
python tools/test_m2_cases.py
python tools/audit_mission.py
python tools/browser_rc4.py
python tools/browser_rc3_motion.py
python tools/browser_mission.py
```

Resultados desta revisão em `validation/rc4/`. Os testes de navegador usam Chromium com ponte HTTP real e armazenamento de teste (não substituem execução nativa do aplicativo). O teste geométrico usa a malha GLB real, rasterização CPU e um ciclo de vida de canvas simulado. As contagens de condições de vértices, normais e índices não são contagens de visitantes nem ensaios clínicos. Foram verificadas quatro resoluções: 1280×720, 1366×768, 1920×1080 e 390×844, com checagem de overflow horizontal; os botões de avanço especificados foram testados em 720p. Não é uma auditoria integral de acessibilidade.

## Pendências de liberação

1. Webcam física e rastreamento sob luz e movimento reais.
2. FPS e uso de CPU/memória no notebook e na TV; especialmente P2Y12, alternância de cenas e gestos simultâneos.
3. Revisão humana de conteúdo clínico e piloto com visitantes.
4. A bancada ainda é uma composição 3D dentro de uma interface 2D; não é um laboratório espacial contínuo. O personagem continua com gestos genéricos e não pega instrumentos de modo físico. Naturalidade sonora e composição geral ainda precisam melhorar.

Fundamentação científica preservada de RC3 (`README_RC3.md` e referências das estações); a revisão é principalmente visual e não altera as interpretações clínicas. Nenhuma nova validação médica foi feita.
