# Genesis Lab RC3 — bancada compartilhada e mecanismos manipuláveis

Candidata de desenvolvimento sobre RC2; seis estações e históricos preservados. **Não homologada para uso público.**

## Novidades e funcionamento
- Nos seis momentos de demonstração, o GLB da Nexo, a mesa e os objetos científicos de referência passam pelo mesmo renderizador e buffer de profundidade. O palco é colocado dentro da área experimental, não na faixa de diálogo. O gesto de demonstração reaproveita a animação Interact; não há cinemática inversa nem contato físico calculado com os instrumentos. A bancada é uma referência, não uma amostra do paciente. O renderizador da visita original não foi substituído. Se a bancada falhar, a Nexo individual e as explicações continuam disponíveis.
- HBB: nove malhas de mesma topologia, entre uma forma bicôncava e uma forma alongada/curva. A mudança entre Escala celular e Mais oxigenação interpola quadros por aproximadamente 850 ms; movimento reduzido salta diretamente ao estado final. Isso ilustra uma possibilidade, não uma taxa de falcização, uma saturação ou uma reversão garantida. Nem toda falcização é reversível. As comparações moleculares, HbF e rotação da RC2 permanecem.
- Diabetes: pâncreas procedural fechado e lobulado com cabeça mais larga e cauda afilada; renderizações CPU locais em dois ângulos. A comparação animada continua esquemática e agora distingue receptor de insulina e transporte GLUT4 no músculo. Girar o pâncreas e rever o sinal não geram eventos clínicos. Não é anatomia segmentada nem cinética da glicose.
- G6PD: duas hemácias tridimensionais de referência sob estímulo oxidativo simbólico igual, com marcadores de dano no exemplo de defesa reduzida. G6PD ajuda a gerar NADPH, necessário para a reciclagem da glutationa reduzida. Símbolos não são contagens, porcentagens, atividade medida ou previsão individual. Toggle e fallback SVG preservados.
- CYP2C19: comparação habitual/reduzida da RC2 e fígado preservados. Nova exploração opcional de P2Y12 na membrana da plaqueta, reaproveitando a geometria esquemática existente. Dois ângulos locais, sem estrutura atômica, ligação molecular simulada, dose ou prescrição. A forma ativa do clopidogrel inibe a sinalização mediada por ADP.
- ABO, diferencial de anemia, mesa de evidências, visor óptico e históricos preservados. Nas demonstrações dessas estações há uma bancada de referência compartilhada; não foi transferida integralmente a bancada de aplicação da visita original.

## Implementação
`clinical-models.js`: malhas, projeções locais, cache limitado às vistas usadas. `clinical-bench.js`: composição única de ator e objetos com profundidade, CPU/GPU, fallback, descarte ao mudar de caso. `nexo-3d.js`: factory opcional somente para a camada clínica; limita taxa-alvo das bancadas a até 8 quadros/s por CPU ou 20 por GPU, não garante FPS. `hbb-model.js`: transição finita com quadros pré-gerados. `clinical-stage.js` / `case-view.js`: composição de área experimental e animação de demonstração. `case-scenes/dm2.js`: visual de pâncreas e distinção receptor/transportador.

Sem dependências novas, downloads externos, alteração de API de evidências, motor genético, formato de histórico ou inicializador. A composição é uma vinheta 3D compartilhada, não um laboratório 3D navegável contínuo. A maioria das decisões clínicas ainda usa alternativas e fichas. O áudio permanece sintetizado, sem novas gravações. A coexistência HBB/G6PD e a revisão humana permanecem abertas.

## Executar
```bash
bash iniciar.sh
# alternativa sem webcam
bash iniciar.sh --no-camera
```
Forme a família, escolha Casos clínicos e investigue qualquer estação. O painel de operação e monitor M7 continuam disponíveis.

## Testes reproduzíveis
```bash
bash iniciar.sh --test
node tools/test_rc3_visual.js
python tools/test_m3_cases.py
python tools/test_m2_cases.py
python tools/audit_mission.py
node tools/test_m5_input.js
python tools/audit_m6_release.py
python tools/browser_rc3.py
python tools/browser_rc3_motion.py
python tools/browser_mission.py
```
Os relatórios ficam em `validation/clinical/` e `validation/mission-browser.json`. As verificações de geometria contam condições individuais dos vértices e índices, não visitantes nem ensaios clínicos. O navegador usa DOM real e ponte HTTP, armazenamento e gestos sintéticos. Não substitui execução nativa, WebGL real, webcam, benchmark no notebook, revisão clínica humana ou piloto. A latência de uma rasterização isolada em Node não é FPS da aplicação.

## Fundamentação consultada
- Doença falciforme, desoxigenação e reversibilidade inicial: https://www.ncbi.nlm.nih.gov/sites/books/NBK482164/ ; https://pubmed.ncbi.nlm.nih.gov/16369974/ .
- Insulina e resistência: https://www.niddk.nih.gov/health-information/diabetes/overview/what-is-diabetes/prediabetes-insulin-resistance ; GLUT4 no músculo: https://diabetesjournals.org/diabetes/article/58/4/847/100/Kinetics-of-GLUT4-Trafficking-in-Rat-and-Human .
- G6PD e NADPH: https://pmc.ncbi.nlm.nih.gov/articles/PMC10281211/ ; glutationa: https://pmc.ncbi.nlm.nih.gov/articles/PMC8448981/ .
- Clopidogrel, P2Y12 e ADP: https://pmc.ncbi.nlm.nih.gov/articles/PMC9287492/ ; https://pmc.ncbi.nlm.nih.gov/articles/PMC9931684/ .

Mantida a atribuição do GLB Quaternius / Suit registrada no projeto. Novas malhas procedurais são originais e didáticas. Nenhuma imagem ou modelo de terceiros foi baixado nesta revisão.
