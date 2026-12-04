# Genesis Lab M6 — Candidata técnica de prévia

## Escopo
M6 revisa M5, recupera o diferencial de anemia do M1, acrescenta duas visualizações HBB e estabelece a matriz de critérios do Plano Mestre. Mantém o motor original, as seis estações independentes, o fluxo original, a Nexo e o inicializador. Não representa aprovação clínica ou homologação presencial.

### Diferencial de anemia
Íris e Teo: adultos fictícios, ambos com cansaço e Hb baixa. O primeiro registro agrupa queixa e hemograma; o segundo agrupa ferritina e perfil de hemoglobinas. São dois registros compostos, não quatro ações independentes. Íris tem ferritina baixa e HbA no painel; Teo tem HbSS confirmado no roteiro e ausência de evidência de estoques baixos (não exclui deficiência). A conclusão exige ambos os registros da mesma pessoa. Não se autoriza suplementação nem se pressupõe exclusão mútua das condições. A API usa `anemia.context` e `anemia.differential_record`; rejeita referências externas, família e valores enviados pelo cliente. O histórico M3 continua aditivo, sem mudança de chave.

### HBB
Comparação qualitativa de maior oxigenação e influência de HbF em modelos de referência. As contagens visuais não são proporções ou medições; não há simulação fisiológica ou previsão de gravidade. Mantém as duas escalas anteriores, SVG de contingência e eventos originais.

### Revisão e qualidade
137 narrações (duas novas por eSpeak), nove efeitos sintetizados preservados. Crédito Suit reconciliado para CC BY 3.0. Nenhuma gravação natural incorporada. Consulte `validation/clinical/m6-claims.md`, `m6-acceptance.csv` e `backlog_M6.csv`.

## Resultados reproduzidos
- `bash iniciar.sh --test`: 113/113 (inclui três novos testes de anemia, quantidade atualizada de áudios).
- 47/47 suítes JS com executores apropriados; relatório `validation/clinical/js-regression-m6.json`.
- `python tools/test_m3_cases.py`: 36 famílias, 864 consultas, 540 percursos lógicos, 9724 verificações.
- `python tools/test_m2_cases.py`: 108 percursos HBB, 4698 asserções, 18 percursos de referência.
- `python tools/audit_mission.py`: 936 asserções da missão original.
- `python tools/browser_m6.py`: seis estações, 23 verificações agrupadas, 84 de largura, 0 erros JS; botões principais verificados dentro da tela em 720p. Uma tentativa anterior interrompida foi descartada.
- `python tools/browser_mission.py`: missão original completa, 49 verificações, 51 de layout, 0 erros JS.
- `python tools/browser_m2_modes.py . validation/clinical`: seis verificações do menu clássico/livre e retorno, 12 eventos preservados. Código de saída 2 intencional para indicar acesso nativo não confirmado; relatório `browser-modes.json`.
- `python tools/audit_m6_release.py`: 285 verificações HTTP locais (recursos, CSP cabeçalho, segurança, identidade de bytes), incluindo todos os 137 MP3, 9 WAV e GLB. Não comprova execução nativa da CSP.
- `bash iniciar.sh --no-camera` iniciou servidor real e retornou health; navegador nativo retornou ERR_BLOCKED_BY_ADMINISTRATOR. A ponte nos testes não é homologação de storage/CSP reais.

Os testes do navegador usam CPU, DOM real, servidor real por ponte, storage simulado e gestos sintéticos. Os 540 percursos são 36 famílias × 5 estações expandidas × 3 modos, não visitantes independentes. A revisão documental não substitui profissional qualificado. T05, T06 e T08 não cobrem integralmente cenário combinado, todas as classes clínicas e exame normal, respectivamente. A revisão de fonte/atribuição final foi seguida pelo smoke HTTP; não foi repetida toda a suíte de navegador após mudanças apenas documentais.

## Uso
`bash iniciar.sh` prepara automaticamente a visão antes do servidor; `bash iniciar.sh --no-camera` usa mouse e teclado. Criar família e abrir Casos clínicos. Leia `VALIDACAO_M7.md` antes de usar com visitantes. Dependências da câmera ainda requerem instalação inicial e Python compatível; não há novas dependências de execução. Para rollback, mantenha o ZIP M5 em outra pasta; não reutilize histórico M6 em versões anteriores sem backup (M5 não conhece anemia diferencial).
