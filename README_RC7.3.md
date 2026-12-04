# Genesis Lab RC7.3 — Ciência que se vê

Executar `bash iniciar.sh` (ou `bash iniciar.sh --no-camera`). Formar a família, abrir Casos clínicos e escolher Anemia diferencial / Investigar meus irmãos.

O piloto familiar usa quatro momentos: conhecer, investigar, decidir e descobrir. As duas consultas de hemograma são agrupadas; a demonstração apresenta referências independentes dos pacientes, com alternância opcional de condição. O avanço registra a demonstração e consulta as duas segundas pistas. As escolhas são feitas separadamente, com os registros de cada pessoa visíveis; a confirmação vincula os dois registros daquele irmão. O agrupamento é transacional no histórico local: todas as ações passam pelas regras existentes antes do compromisso. A API de exames é consultada individualmente, sem mudar a ordem ou os dados do motor. Registros anteriores podem ser retomados conforme a fase já alcançada. O fluxo novo tem cinco ações essenciais do início do caso à conclusão, sem contar erros, exploração opcional e retorno ao centro. O caso de referência não mudou.

Os novos desenhos são Canvas 2D e projeções da malha celular existente, com alternativa ilustrativa programática. Não são imagens de exames, nem simulações quantitativas. A aparência vem dos personagens reais da sessão; contexto adulto e exames são fictícios. Não são prescrições. Não foi produzida uma nova voz. O fluxo não obriga a alternância das referências visuais, nem exige seleção manual das evidências: a fundamentação associa os dois registros exibidos de cada irmão, reduzindo a exigência de raciocínio independente.

## Validação reproduzível

- `python -m unittest discover -s tests -q`
- `node tools/test_rc71_input.js`
- `node tools/test_rc6_orbit.js`
- `python tools/browser_rc73.py`
- `python tools/browser_rc73_other.py`

Os testes de navegador usam Playwright, Chromium, ponte HTTP e armazenamento de teste. O piloto foi testado com cliques convencionais e alternância de condições, rejeição atômica de uma decisão incorreta e retomada. 20 verificações de layout do piloto e 44 dos outros dois casos familiares (sem rolagem horizontal, botão principal visível no desktop quando verificado). Não foram realizados testes físicos de gestos, nova voz, desempenho no notebook ou avaliação com visitantes. Não foram repetidas todas as suítes históricas de navegador. Os outros casos e a visita original permanecem com seus layouts anteriores. A arte ainda é esquemática; não houve geração de imagens raster externas nesta revisão. Revisão clínica humana pendente.
