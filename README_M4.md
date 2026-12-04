# Genesis Lab — M4 | Predisposição não é destino

Prévia integrada sobre M3. Forme a família na visita original e entre em **Casos clínicos → Mesmo histórico, futuros diferentes?**. O comando `bash iniciar.sh` permanece byte a byte idêntico ao M3; `bash iniciar.sh --no-camera` dispensa visão. A camada clínica funciona por mouse/teclado, não por gestos físicos ainda. Não é dispositivo médico.

## Escopo e decisões

O M4 introduz uma quinta estação funcional. As referências adultas Lia (46) e Caio (48) são independentes de Alex e Dani, não são parentes gerados pelas placas nem pacientes reais. Ambos têm história familiar de DM2 e não relatam sintomas no roteiro. Lia trabalha em turnos e não tem exames recentes; Caio tem acesso a retorno e um registro fictício de glicemia plasmática em jejum de 132 mg/dL, isolado e não confirmado. Este número é um dado roteirizado, não inferido do DNA ou calculado por hábitos. A decisão é discutir rastreamento e apoio adequado à rotina de Lia, e confirmação laboratorial/avaliação de Caio. Não se atribui resistência à insulina, diagnóstico ou prescrição a nenhuma das referências. Ausência de exame não significa resultado normal. A estação não fornece uma previsão quantitativa de risco ou aconselhamento individual.

## Fluxo

1. Consultar os históricos individuais (antes da demonstração).
2. Comparar duas representações de referência, enviando o mesmo sinal de insulina a ambas. O músculo é usado como exemplo de tecido sensível à insulina; a resposta habitual facilita a entrada de glicose e a reduzida dificulta. O desenho do pâncreas é simbólico, não anatomia 3D. As partículas são símbolos qualitativos, não medidas, doses, velocidades ou proporções fisiológicas. Os cenários não correspondem a Lia e Caio. As duas observações são registradas separadamente e não constituem evidências clínicas.
3. Consultar os registros de exames. Não é coleta ou medição virtual da glicemia; o visitante recupera um registro roteirizado ou a informação de ausência de exame.
4. Fundamentar cada decisão com as duas pistas da pessoa correta. O histórico familiar não confirma diabetes; decisões trocadas ou incompletas são rejeitadas, sem apagar os resultados.
5. Rever a conclusão e retornar ao mapa. As outras estações são independentes. O fluxo de DM2 tem uma única modalidade pública de prévia, como G6PD, CYP2C19 e ABO.

## Arquitetura

- `lab/dm2.json`: fixtures fixas, versionadas, sem qualquer entrada de dados pessoais.
- `lab/clinical_dm2.py`: fachada de evidência; aceita apenas as duas referências e métodos cadastrados. Não chama `conceive`.
- `lab/clinical_extra.py`, `lab/clinical_cases.json`: integração ao catálogo existente.
- API `POST /api/clinical/v1/exam`, `caseId=dm2.prevention`, `method=prevention.context` ou `glucose.record`, `arg=read`, `requestId=aN`, `ruleVersion=r4+clinical-v1`, `subject={kind:reference,id:ref:dm2:lia:v1}` (ou Caio). Campos e procedência são verificados no servidor; o cliente valida os resultados das fixtures. Não é autenticação para uso clínico.
- `case-expansion.js`: extensão da máquina de estados M3; eventos `observe` aceitam somente `habitual` e `reduced`, após ambos os contextos e antes de `demo`. A decisão requer as duas evidências individuais. A versão da chave `genesis.clinical.m3` permanece a mesma por compatibilidade: a extensão é aditiva; o histórico continua armazenando eventos, não resultados. Históricos de M3 continuam reaplicáveis, e o reset da visita original limpa a chave. Uma versão antiga M3 não conhece o novo ID: não fazer downgrade com histórico M4 sem backup.
- `case-scenes/dm2.js`, `case-scenes/expansion.js`, `case.css`: comparação SVG, animação de sinal/glicose, estado estático após a observação e preferência de movimento reduzido. Sem bibliotecas adicionais.

## Fundamentação

- F8: Sociedade Brasileira de Diabetes, Diagnóstico de diabetes mellitus, ed. 2026: https://diretriz.diabetes.org.br/diagnostico-de-diabetes-mellitus/ — avaliação de risco, rastreamento e necessidade de confirmação de um exame isolado alterado no contexto assintomático. O roteiro não estabelece critérios de urgência ou periodicidade individual.
- F9: NIDDK, Insulin Resistance & Prediabetes: https://www.niddk.nih.gov/health-information/diabetes/overview/what-is-diabetes/prediabetes-insulin-resistance — resposta reduzida à insulina e papel do contexto e da prevenção. A estação não infere a condição de indivíduos a partir do desenho.
- Referências consultadas em 2026-12-02. Revisão clínica e pedagógica humana permanece obrigatória antes da homologação pública.

## Testes e reprodução

`bash iniciar.sh --test`, `python tools/test_m3_cases.py`, `python tools/audit_m2_regression.py`, `python tools/audit_mission.py`, `python tools/browser_m4.py`.

- 110 testes Python; 46 suítes JS selecionadas pelo executor completo; 720 consultas à fachada científica sobre 36 famílias (inclui 144 consultas a referências DM2 repetidas nas famílias); 432 percursos lógicos (108 DM2, os demais M3); 8.104 asserções. Os testes do M3 foram ampliados para o novo caso, mantendo as verificações existentes.
- 936 asserções da missão original (36 famílias). Dois percursos clínicos de navegador aprovados; cada um conclui DM2, G6PD, CYP2C19, ABO, recupera os quatro históricos e abre as duas escalas HBB. Verifica rejeição da interpretação determinista, de pistas de outra pessoa e avanço prematuro. 64 verificações de largura em quatro resoluções, além dos botões-chave em 720p. Zero erros JS nos percursos clínicos aprovados. O HBB não foi concluído integralmente nesta rodada de navegador.
- Navegador: DOM Chromium, ponte para servidor HTTP e armazenamento simulado. Não equivale à navegação nativa, webcam, WebGL ou estudo com visitantes. Ver `validation/clinical/browser-m4.json`, `cases-m4.log`, `unit-m4.log` e relatório de release. As contagens não representam pessoas reais.

## Pendências e limites

M4.1–M4.3 prévia integrada e testada; M4.4 (OCA2/MODY) continua opcional e não implementado. Diferencial de anemia por ferro, comparação interativa HbF e as pendências M0–M3 continuam abertas. A arquitetura não foi unificada em uma única máquina para HBB e demais casos; a camada expandida agora suporta dois eventos de observação adicionais. O modelo pancreático é SVG, não GLB nem simulação metabólica. A Nexo clínica é textual, gestos e som ainda não estão integrados nessas páginas. M5 deverá reaproveitar a Nexo, renderizadores, áudio e gestos originais, com orçamento de desempenho e fallback; M6 exige revisão científica e M7 homologação física. Não há novos downloads na execução clínica.

Regressão adicional da missão original no navegador: percurso completo aprovado, 49 verificações de percurso, 51 de layout, zero erros JavaScript; gestos sintéticos incluídos. Não reexecutadas integralmente visita clássica e exploração livre.
