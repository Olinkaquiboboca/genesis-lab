# Genesis Lab M5 — O laboratório conversa

Prévia de desenvolvimento. Cinco estações clínicas e visita original preservadas. Não é uma versão homologada para apresentação pública. M0/M1/M3/M5 ainda possuem pendências; revisão clínica humana, webcam, WebGL e ensaio presencial não foram executados aqui.

## Uso

`bash iniciar.sh` (prepara a visão antes do servidor se necessário); `bash iniciar.sh --no-camera` para uso sem visão. Forme a família e abra Casos clínicos. Use Gestos no cabeçalho (o estado e a calibração válidos da visita original são reaproveitados na entrada); os botões de seta rolam a página sem mouse. Abra a mão, aponte, feche a pinça e abra novamente sobre o mesmo controle. Joinha mantido somente avança quando existe uma única ação explícita `data-clinical-next` visível. Em ABO, pegue a pipeta e solte sobre uma amostra, ou selecione a pipeta e confirme a amostra por duas pinças. Perder a mão, mudar o destino durante a soltura ou cancelar impede o commit. Mouse/teclado podem aplicar diretamente os reagentes; o mesmo controlador valida todas as ações. Voz e Sons são independentes; clique físico inicial pode ser necessário pelas políticas do navegador. Ouvir repete a fala; II pausa a Nexo. Perguntas opcionais trocam a orientação pela resposta e permitem retornar, sem criar eventos científicos.

## Implementação

- `clinical-input.js`: adaptador de `Interaction.Gate`, `Advance` e `Transfer`; somente ativa controles DOM semânticos. Usa `/api/ux-hand` quando habilitado, sequências novas, timeout de 550 ms, neutralização em perda de mão, mudança de documento e renderização. Dois passos expiram em 20 s. A soltura exige duas aberturas no mesmo destino. Não reimplementa evidências nem altera a API. A calibração é transferida em sessionStorage com validação de limites. Rota original tem uma única adição para essa transferência. Calibração nova é realizada na visita original; câmera física não testada. Rolagem por setas, não por gestos de movimento contínuo.
- `clinical-stage.js`: uma instância Nexo3D para todas as telas, reutiliza GLB, expressões, animações e boca por envoltória RMS. Canvas 240x248 para reduzir custo; o padrão da visita original permanece 520x536. A legenda permanece em falha gráfica; pause e pagehide interrompem a animação. Reações usam o rig existente. 24 falas sintetizadas localmente por eSpeak e 6 perguntas opcionais; 135 narrações no total. Os 111 MP3 anteriores são byte a byte preservados. A narração não é voz humana gravada. Efeitos locais existentes são ativados por eventos confirmados ou erro; não foram incorporadas gravações novas (DNS indisponível). A ferramenta `tools/import_lab_sound.py` permanece disponível.
- `case-scenes/expansion.js`: mecanismo G6PD ilustrado com comparação de proteção habitual/reduzida; CYP2C19 com projeção do fígado do `LiverLab` por rasterização CPU, rotas e efeito qualitativo nas plaquetas; ABO com demonstração genérica de reconhecimento/ausência de marca e pipeta gestual. Reaproveita cubas de `Bench3D`; não mostra resultado antes da consulta. Diabetes mantém os dois cenários obrigatórios do M4. HBB mantém as escalas celular e molecular 3D. Os novos controles de demonstração não são exames nem mudam decisões. Não implementa uma bancada 3D totalmente compartilhada nos casos clínicos. HBB oxigenação/HbF, modelo anatômico 3D do pâncreas e G6PD ainda requerem aprofundamento.
- `clinical.html`, `case.css`, `case-view.js`: faixa de Nexo persistente, feedback visual, navegação acessível por controles, composição compacta. O mapa clínico e os registros permanecem separados do legado; não foi reescrita a máquina de estados. A interface mantém bastante texto; não confundir integração com transformação artística completa.

## Pesquisa aplicada

- W3C, WCAG 2.2, 2.5.7, alternativas ao arraste: https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements . O desenho tem alternativa de clique; não certifica conformidade WCAG.
- CPIC, G6PD e proteção eritrocitária por NADPH: https://pmc.ncbi.nlm.nih.gov/articles/PMC10281211/ . Demonstração genérica, sem modelo quantitativo, sem atividade individual.
- ZooFari, Water drops dripping, Wikimedia Commons, CC BY-SA 3.0: https://commons.wikimedia.org/wiki/File:Water_drops_dripping.ogg . Não redistribuído; tentativa de acesso ao host upload.wikimedia.org falhou por DNS. Os nove efeitos do pacote são os mesmos sintetizados da base.

## Testes reproduzíveis

```
bash iniciar.sh --test
node tools/test_m5_input.js
python tools/test_m3_cases.py
python tools/audit_m2_regression.py
python tools/browser_m5.py
python tools/browser_mission.py
```

`browser_m5.py` usa Chromium, DOM real, ponte HTTP real (incluindo bytes GLB/MP3/WAV), armazenamento simulado e quadros de mãos sintéticos. Não é validação da navegação HTTP nativa, da câmera física ou do alto-falante. Testa decodificação de áudio, não a qualidade da fala no equipamento. O navegador percorre as cinco estações, inclusive a referência HBB e o retorno/retomada das quatro estações expandidas. O teste legado usa ponte real e quadros sintéticos. As execuções Python iniciais falharam pelo contador fixo de 111 narrações (atualizado para 135) e um timeout do inicializador em concorrência com outros testes; a execução isolada posterior passou. Nenhum teste de ciência foi relaxado. A contagem de narrações novas é intencional e o teste continua verificando manifesto, nomes, conteúdo HTTP e arquivos reais.

## Pendências explícitas

Não há revisão humana, benchmark no notebook, WebGL ou webcam física homologados. Não há gravação natural nova, conversação livre ou sincronização por fonema. Os mecanismos G6PD/diabetes permanecem SVG, a Nexo não compartilha o mesmo buffer de profundidade com as estações clínicas, e os exames de HBB/G6PD/CYP2C19/diabetes são seleções semânticas, não instrumentos físicos arrastáveis. Não foram reexecutadas todas as escalas antigas nem a visita clássica completa. O diferencial de anemia e a comparação HbF não foram esquecidos: permanecem pendências da recuperação científica M3. Antes do congelamento M6, decidir se entram no escopo da candidata ou permanecem explicitamente indisponíveis; não ocultar como se implementados. As cinco estações existentes continuam prévias.
