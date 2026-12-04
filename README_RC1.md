# Genesis Lab RC1 — ampliar sem perder o caminho

Candidata técnica para ensaio. **Não homologada.** Base M7. Como não chegaram medições físicas, esta revisão resolve duas lacunas científicas de M6, não representa correções verificadas no notebook. As seis estações permanecem prévias; revisão humana antes do piloto.

## Novidades
- Diabetes: Nina, 47 anos, histórico familiar, sem sintomas relatados, exames fictícios em faixa de referência (jejum 92 mg/dL, HbA1c 5,3%). Não significa risco zero; discutir prevenção e repetição do rastreamento. Lia e Caio mantêm resultados originais. Três cenários independentes; não são inferidos do DNA dos irmãos.
- CYP2C19: roteiro curto original (Ana, Leo, Ivo) preservado; opção **Comparar cinco perfis** no centro. Acrescenta Bia (*2/*2, lento), Rui (*1/*17, rápido), Luz (*17/*17, ultrarrápido), todos no contexto fictício ACS/PCI. Ana normal, Leo intermediário e Ivo intermediário sem indicação continuam. Normal/rápido/ultrarrápido compartilham a discussão de cuidado; intermediário/lento discutem alternativa com equipe e contraindicações. Não prescreve nem garante resposta. Não é indicação de genotipagem universal.
- Evidências ordenadas por pessoa, progresso por etapa, indicador de seleção, lista rolável com botões nas comparações maiores. Duas novas narrações e respectivas envoltórias de intensidade; os sons continuam sintetizados.
- Acesso, mecanismos, Nexo, guardas, servidor, motor, placas e inicializador M7 preservados. Não há novas dependências de execução.

## Persistência e reversão
A chave `genesis.clinical.m3` continua igual. A codificação dos eventos ganha `cohort`: histórico sem o campo é grupo 1; novo DM2 é grupo 2. CYP curto usa grupo 1, ampliado é `cyp.therapy:profiles` (grupo 2). Uma sessão DM2 antiga pode abrir `dm2.prevention:expanded` separadamente. A API mantém IDs científicos originais, respostas são reconstruídas no replay, não importadas como fatos. Não se modifica o resultado de uma referência já existente. Uma atualização reversa para M7 não é garantida após iniciar roteiros ampliados; preserve uma cópia do histórico/ambiente anterior. O antigo M7 pode rejeitar o novo grupo ao reaplicar seus eventos. Não apague o histórico para contornar uma falha.

## Executar
`bash iniciar.sh` (ou `bash iniciar.sh --no-camera`). Forme a família e abra Casos clínicos. Continue a utilizar `operacao/painel.html`, `tools/monitor_m7.py` e `VALIDACAO_M7.md` para o ensaio físico. O roteiro de cinco perfis não é uma missão rápida. Não use o piloto para afirmar duração ou diversão antes de medi-las.

## Testes reproduzíveis
```
bash iniciar.sh --test
python tools/test_m3_cases.py
python tools/test_m2_cases.py
python tools/audit_mission.py
node tools/test_m5_input.js
node tools/test_m7_guard.js
node tools/test_m7_operator.js
python tools/audit_m6_release.py
python tools/browser_rc1.py
python tools/browser_mission.py
```
Os scripts de navegador anteriores M3–M6 são históricos e pressupõem os grupos antigos; `browser_rc1.py` é o roteiro clínico atualizado. Requerem Playwright/Chromium no desenvolvimento, não no uso. Ponte HTTP + DOM + armazenamento simulado; não homologam câmera física, WebGL, persistência nativa ou revisão humana. Leia `validation/clinical/rc1-acceptance.csv` e os resultados `*-rc1*`. T05 continua parcial: não há investigação combinada HBB/G6PD. Não há novos efeitos naturais ou integração 3D completa; o aprofundamento científico não deve ser confundido com qualidade artística comprovada.

## Referências científicas consultadas
- SBD, Diagnóstico de diabetes mellitus, edição 2026: https://diretriz.diabetes.org.br/diagnostico-de-diabetes-mellitus/ — jejum/HbA1c na referência não eliminam necessidade de prevenção e rastreamento conforme contexto; confirmação de exame alterado isolado.
- CPIC 2022, CYP2C19 e clopidogrel: https://pmc.ncbi.nlm.nih.gov/articles/PMC9287492/ — cinco classes e condutas no contexto ACS/PCI; não define necessidade de tratamento por genótipo isolado.
