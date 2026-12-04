# Genesis Lab M7 — candidata para ensaio presencial

**Não homologada.** M7 prepara a avaliação presencial e corrige dois riscos de operação, sem alterar os resultados científicos do M6. As seis estações permanecem prévias até revisão humana do conteúdo. O ambiente de desenvolvimento não possui câmera, TV ou visitantes e bloqueia o acesso HTTP local direto pelo Chromium.

## 1. Começar

Extraia em uma pasta nova. Em `genesis_lab`, execute `bash iniciar.sh`. A preparação de visão permanece idêntica ao M6, antes da inicialização do servidor. Sem câmera: `bash iniciar.sh --no-camera`. Após formar a família, **Casos clínicos** é agora uma escolha principal, ao lado de **Sangue e remédio**. No momento dessa escolha, use pinça, mouse ou teclado: joinha não deve selecionar um caminho arbitrariamente.

## 2. Operação — painel separado

Abra `operacao/painel.html` como arquivo local em outro dispositivo ou janela do operador. O painel não depende do servidor nem de instalação. Não é uma página de visitante. Os registros ficam em memória: exporte JSON periodicamente e importe o mesmo arquivo para retomar. Não introduza nomes, imagens, dados clínicos reais ou identificadores pessoais. A importação do painel aceita apenas o esquema de categorias e contagens. A revisão humana deve ocorrer antes do piloto com visitantes; não marque uma verificação que não observou.

O painel agrega as 36 leituras (12 placas × 3), 10 resets, seis estações, revisão humana, tarefas de gesto, duração, compreensão, diversão declarada e incidentes. Uma sessão abandonada permanece no denominador. A meta adicional proposta para o piloto inicial é 12 percursos rápidos e pelo menos quatro registros por pilar (diagnóstico, prevenção, tratamento), com no mínimo cinco tarefas de cada tipo de gesto. São alvos pragmáticos de avaliação formativa, não estimativas populacionais nem certificação. O operador pode usar o protocolo e justificar mudanças em futuras versões. Diversão não possui limiar de aprovação formal nesta candidata; registre a percepção para orientar revisão.

## 3. Monitoramento durante o ensaio

Depois de iniciar o servidor **com câmera**, deixe a experiência aberta e use outro terminal, na mesma pasta:

```bash
python3 tools/monitor_m7.py --out ensaio-m7.json
```

O padrão é 3600 segundos, amostragem a cada 5 segundos. A ferramenta não inicia outro servidor. A nova rota `/api/clinical/v1/diagnostics` lê somente estados e sequência da visão, sem modificar o lease de leitura ArUco, sem guardar coordenadas, imagem ou perfil de placa. O JSON inclui duração real, latências HTTP P90, contagens, falhas e estado da câmera. Se interromper com Ctrl+C, gera relatório parcial. Importar no painel. Um teste `--manual` não habilita o critério físico. O monitor não mede FPS, latência de gesto, acerto da placa ou qualidade sonora; essas verificações permanecem observacionais. Não inicia scanner por conta própria. Não representa uma prova de que o visitante utilizou a interface durante todo o ensaio.

Diagnóstico adicional: `python3 tools/diagnostico_local.py . --benchmark --out medicao-notebook.json`. Use `--camera` apenas quando não houver outro processo usando o dispositivo. Preparação explícita opcional `--prepare-vision`. Node é necessário somente para o benchmark. O monitor usa a biblioteca padrão Python e não adiciona dependências de execução ao laboratório.

## 4. Proteção de histórico

`clinical-guard.js` captura a identidade das placas/sementes e as duas chaves clínicas. Confere antes de ações, depois de respostas assíncronas e antes de gravar; se detectar reset ou escrita por outra aba, suspende o documento clínico e exige recarregar. A comparação não é transação multiaba atômica; não é um bloqueio entre todos os processos. Operar com apenas uma aba de visitante. A proteção reduz a possibilidade de ressuscitar dados de uma família anterior e de sobrescrever o histórico de outra aba, não altera as evidências confirmadas. Em armazenamento indisponível, a estação clínica suspende novas gravações em vez de continuar com histórico não confiável.

## 5. Procedimento e critérios

Leia `VALIDACAO_M7.md`, `validation/clinical/m6-acceptance.csv` e `validation/clinical/m6-claims.md`. A matriz permanece parcial nos critérios T05 (coexistência), T06 (mais perfis CYP na estação clínica), T08 (exame normal explícito) e nas homologações nativa/física e humana. O M7 não altera esses critérios, nem cria novos casos não revisados. O painel considera pronto para decisão humana apenas quando todas as metas registradas forem atingidas, sem incidentes P0/P1 abertos. Isso não substitui a matriz completa nem a aprovação humana final. Se uma falha crítica surgir, interrompa o piloto e repita após correção. Não apague a observação original; exporte o registro antes de retestar.

## 6. Reproduzir verificações automatizadas

```bash
bash iniciar.sh --test
node tools/test_m7_guard.js
node tools/test_m7_operator.js
python3 tools/audit_m6_release.py
python3 tools/browser_m7_guard.py
python3 tools/browser_m7_operator.py
python3 tools/browser_m6.py
python3 tools/browser_mission.py
```

Os scripts de navegador exigem Playwright/Chromium no ambiente de desenvolvimento (não são dependências de execução). Os testes específicos de guard usam DOM, HTTP real e armazenamento simulado; o painel é testado com HTML real, registros sintéticos e sem coleta de dados pessoais. Testes não equivalem a ensaios físicos.

## Referências de avaliação

- Exploratorium, *Developing Interactive Exhibits with Scientists* (2018): https://pmc.ncbi.nlm.nih.gov/articles/PMC6059193/ — iteração, avaliação em contexto real e observação de visitantes.
- W3C, WCAG 2.2: https://www.w3.org/TR/WCAG22/ — alternativas ao arraste, alvos, foco e acessibilidade. Não há certificação WCAG.

**Status:** preparação do M7 concluída no ambiente remoto, homologação presencial e piloto ainda a executar. A candidata não está liberada para público.
