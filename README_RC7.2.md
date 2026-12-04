# Genesis Lab — RC7.2 | Cada pessoa importa

## Escopo
Integração dos irmãos da família virtual aos três casos que antes usavam exclusivamente referências independentes: anemia diferencial, diabetes e farmacogenômica. HBB, ABO e G6PD já usavam a família. As seis estações permanecem disponíveis. Os casos históricos não foram substituídos: use **Comparar referências** (ou **Retomar referências**) quando desejar. Os controles de seleção assistida da RC7.1 permanecem.

## Executar
```bash
bash iniciar.sh
# sem câmera
bash iniciar.sh --no-camera
```
Forme a família na visita original, abra Casos clínicos e selecione **Investigar meus irmãos** nas três estações. A versão manual não precisa de dependências de visão. A primeira instalação da visão pode exigir internet.

## Dados e limites
- O servidor recalcula a identidade a partir dos pais e da seed; rejeita identificadores incompatíveis, campos extras e seeds inválidas. Não muda a aparência nem o painel herdado. A interface usa os retratos pré-renderizados dos modelos originais; não são novos modelos 3D em tempo real.
- Anemia: cansaço, hemoglobina reduzida e estado de ferritina são elementos fictícios de um cenário adulto. HBB é o genótipo herdado do painel, não um exame confirmatório. Quatro interpretações: ferro, painel SS, ambas as pistas ou evidência insuficiente. Traço AS não é tratado como doença falciforme.
- Diabetes: histórico familiar e contexto de rastreamento são fictícios, não inferidos dos loci do painel. Três cenários: sem exame recente, glicemia de jejum alterada isolada ou resultado dentro da referência. Não usa HbA1c no percurso familiar, evitando pressupor sua interpretação em hemoglobinopatias. Não calcula risco nem diagnostica diabetes.
- Farmacogenômica: CYP2C19 vem do painel real da simulação; o contexto coronário adulto é fictício. Sem indicação apresentada, o DNA não cria necessidade de medicamento. Com indicação hipotética, o perfil pode fundamentar discussão clínica, não prescrição.
- A seed permite reproduzir cenários; a seleção dos contextos usa partes da seed, não genótipos ou aparência. Não é distribuição epidemiológica, não representa prevalências e os cenários são independentes entre estações, não um prontuário clínico unificado. Irmãos podem ter pistas/decisões iguais; não se forçam diferenças.
- Referências antigas mantêm seus IDs e regras. Os novos percursos usam chaves `:family`, coorte 3, no mesmo armazenamento. RC7.2 lê históricos antigos; não se promete compatibilidade ao voltar para RC7.1 após criar novos registros.
- O navegador confere os resultados recebidos contra o cenário reproduzível e o perfil familiar, além de amostra, pessoa, método e evento. A associação de evidências e recuperação por replay permanecem obrigatórias.
- Fontes: CPIC 2022, DOI 10.1002/cpt.2526; NIDDK Diabetes & Prediabetes Tests; fontes clínicas F3, F8, F9, F10 e F6 já presentes na plataforma. Revisão clínica humana ainda pendente. Nenhum resultado é medido ou aplicável a visitantes reais.

## Testes executados
```bash
bash iniciar.sh --test
python tools/test_rc72_family.py
python tools/test_m3_cases.py
node tools/test_rc71_input.js
node tools/test_rc6_orbit.js
python tools/browser_rc72.py
```
119 testes Python; 36 pares parentais × 6 indivíduos para as verificações de API; 108 famílias em 324 percursos JS, 108 replays, 2916 verificações explícitas; 648 percursos históricos e 14296 verificações; 18 de entrada e 142 de órbita. No Chromium: três novos percursos completos, recuperação após recarregar, 64 verificações de layout em quatro resoluções; 0 erros JS. O primeiro teste encontrou avanço de anemia ligeiramente fora da tela em 720p; ajustado e revalidado. Testes do navegador usaram DOM real, servidor por ponte HTTP e armazenamento simulado. Não reexecutei toda a bateria de navegador RC7.1, nem a visita original nesta revisão. Webcam física, voz definitiva, desempenho real, revisão clínica humana e usabilidade presencial não validados.

## Pendências RC8
Esta revisão prioriza identidade e regras clínicas, não direção artística, nem redução integral das etapas. A voz permanece a antiga; alguns novos textos podem não ter narração gravada. O mecanismo permanece uma demonstração qualitativa, não visualização individual medida. Novas ilustrações e reconstrução do caso-piloto: RC7.3. Não há novo SVG nem dependências de execução.
