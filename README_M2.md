# Genesis Lab — M2 | Primeira investigação clínica integrada

**Prévia de desenvolvimento.** Base congelada R95 (SHA-256 do ZIP: `36d7e279de1831ff6a66a896863945f6f146f416f6076641edcf969983fc17aa`). M0/M1 mantêm suas pendências presenciais e de revisão clínica. M2 integra uma fatia vertical HBB; não publica os demais casos, não substitui a visita rápida original e não transforma a demonstração em orientação médica.

## Experimentar

1. Extraia `genesis_lab` em uma pasta e execute `bash iniciar.sh --no-camera` para testar sem câmera. Para utilizar as placas e os gestos da visita original, `bash iniciar.sh` mantém a preparação automática da visão **antes** do servidor. O inicializador é byte a byte igual ao R95.
2. Abra a URL local informada pelo servidor. Forme Alex e Dani pelas placas ou pelo seletor de perfis. Na página da família, escolha **Casos clínicos** no cabeçalho; no modo livre, use o mapa → **Casos clínicos · prévia**. A rota `/clinical` recupera a família previamente formada.
3. Escolha Missão rápida (hipótese opcional), Investigação clínica ou Laboratório livre (hipótese requerida nesta fatia). Os três compartilham o mesmo caso e persistência; não são três catálogos completos. Leia as hemoglobinas de ambos, observe o mecanismo ilustrado, consulte HBB de ambos e, se AA/AA, examine Ravi (referência independente). Discuta o cuidado de cada pessoa com as duas evidências correspondentes.
4. **Centro de investigação** suspende a investigação e preserva o progresso. **Visita original** volta ao fluxo legado e conserva o histórico v1. Família, ABO, medicamento e resumo usam bookmark seguro; uma subescala avançada retorna à estação-base (não a câmera/zoom exatos). O retorno nativo ainda deve ser homologado. **Nova família**, confirmada na visita original, apaga v1 e v2.
5. As telas clínicas são HTML/SVG e mouse/teclado. Os gestos físicos, a Nexo 3D/voz e os sons não foram adaptados às novas telas; pertencem a M5. Nada foi removido do legado.

## Arquitetura

- `lab/clinical_cases.json`: catálogo declarativo, uma prévia HBB e cinco drafts internos (G6PD, CYP contextualizado, DM2, anemia diferencial, ABO contextualizado). O GET não expõe drafts nem gabaritos. Os IDs de cenas opcionais são roadmap, não assets implementados.
- `lab/clinical.py`: fachada sem estado que reconstrói a pessoa pelo `conceive` original, valida o ID e a seed; fornece inferência de hemoglobinas, fato de painel HBB e origens parentais, ou exame roteirizado de referência. Nenhuma entrada de saúde real. Sem percentuais inventados, sem gravidade prevista.
- `lab/server.py`: `/api/clinical/v1/{cases,sources,health}` (GET), `/api/clinical/v1/exam` (POST); mantém Host/Origin, CSP, MIME e limite legado; novos exames limitados a 4 KiB. HTTP 400/403/404/409/413/415 conforme falha. A ordem educacional é validada pelo reducer, não por uma sessão de servidor; API local não é barreira contra inspeção intencional do computador.
- `case-registry.js`: versão e regras de disponibilidade; `clinical-ledger.js`: chave semântica pessoa+método, valida resposta e procedência; `case-session.js`: eventos sequenciais, guardas e conclusão derivada. A máquina atual implementa HBB; a expansão de regras de outros casos é trabalho M3/M4, sem fingir generalidade completa.
- `case-storage.js`: chave `genesis.clinical.v2` (versão 2), família/seed, eventos canônicos e bookmark. Não armazena resultado bruto, diagnóstico derivado ou flag de conclusão. Reconstitui dados via API e reexecuta as regras. Migração lê v1 e reaplica `Journey.replay`/`Specimens` para projetar registros ABO/CYP; não duplica os eventos em v2. Histórico v1 preservado. A divergência familiar não é mesclada. Histórico v2 inválido abre confirmação de recuperação, sem sobrescrita automática. Ações clínicas só são persistidas após resposta validada. Falha de storage é informada, permite continuar em memória se a família já foi recuperada.
- `case-view.js`: shell, carregamento, mapa e transporte; `case-scenes/hbb.js`: vista específica; `case-dialogue.js`: falas textuais de Nexo; `case.css`: layout responsivo. A navegação usa outro documento (mesmo servidor e mesma origem) para não coexistir com os listeners/loops legados. `pagehide` invalida o epoch; `pageshow` do bfcache recarrega o estado. Não é uma arquitetura multiusuário/multiaba sincronizada.
- `app.js`, `index.html`, `style.css`: ponto de entrada pós-família, opção no mapa e retorno seguro; corrigem D03 ao selecionar modo inicial por `location.pathname`, sem inserir script inline e sem relaxar a CSP.

### Contrato de exame (exemplo)

```json
{"caseId":"hbb.investigate","subject":{"kind":"family","parents":["P01","P04"],"seed":"00000000000000000000000000000000","id":"ID calculado pelo motor"},"method":"hemoglobin.pattern","arg":"read","requestId":"a2","ruleVersion":"r4+clinical-v1"}
```

O ID precisa ser exatamente o do motor. Referência usa apenas `{"kind":"reference","id":"ref:hbb:ss:v1"}`. Resposta contém `requestId`, `eventId`, `subjectId`, `caseId`, `sampleId`, `method`, `kind`, `result`, `limits`, `claimIds`, `sourceIds`, `ruleVersion`. Não se envia resultado no request. `sampleId` é namespace derivado determinístico da pessoa e do tipo de amostra; a nova UI não implementa coleta/transporte físico de tubos. O reducer impede leitura HBB antes de hemoglobinas e demonstração, care antes das leituras, referência antecipada e repetição semântica; falha ou resposta com identidade incorreta não comita. Ilustração não equivale a evidência. Care requer as duas evidências do mesmo sujeito e interpretação compatível com ambas; erros mantêm seleção e registros para revisão.

## Validação e reprodução

```bash
bash iniciar.sh --test
python tools/test_m2_cases.py
python tools/audit_m2_regression.py
python tools/browser_m2.py
python tools/browser_m2_modes.py . validation/clinical
python tools/browser_mission.py
```

Node, Playwright e Chromium são ferramentas de validação, não novas dependências de execução. `browser_m2_modes.py` retorna código 2 quando a visita pelo menu passou mas o acesso nativo ficou bloqueado; código 1 é falha do menu. O navegador do ambiente bloqueia navegação HTTP local direta; os testes utilizaram HTML/DOM reais e uma ponte para o servidor real com storage simulado. Não são homologação do navegador nativo nem da webcam. Relatórios ficam em `validation/clinical/`; registros legados R95 e anteriores permanecem históricos.

Resultados: 102 testes Python (98 legados + 4 novos); 45 suítes JavaScript incluindo 44 legadas; 36 famílias, 144 consultas de exame HBB/hemoglobinas verificadas; 108 percursos da máquina de estados e 4.698 asserções, 18 percursos de referência AA/AA (seis famílias, três modos, sementes 0 e 1; não prevalência); 936 asserções da missão original; 49 verificações de percurso e 51 de layout na execução completa legado; 6 grupos de verificação e 20 verificações de largura do navegador clínico (5 telas, quatro resoluções), teclado e confirmação de recuperação; teste específico do botão de cuidado visível em 720p; 6 verificações do modo clássico/livre. Zero pageerrors nos percursos aprovados. Não são contagens de pessoas reais. A primeira execução da UI mostrou excesso de altura no cuidado; foi substituída por discussão individual com fichas em duas colunas e revisão retestada. Uma regra do CSS legado ocultava a entrada clínica em modo guiado, corrigida e validada pelo teste clássico.

## Pendências explícitas

- M0/M1: revisão clínica/didática humana, navegador nativo, webcam/TV e benchmark presencial. A interface marca a investigação como prévia.
- M2: não foi possível verificar o salto real de documento `/journey` → `/clinical` → `/journey` com storage nativo, nem a rota clássica direta em Chromium. O HTTP, o DOM de cada página, a existência dos controles, o contrato v1/v2 e a seleção do modo via pathname foram verificados separadamente. O conflito inline/CSP foi removido; não declarar rota nativa homologada. A marcação do ponto de retorno avançado é simplificada. Migração mantém v1 intacto; não reescreve automaticamente v1 corrompido.
- M3: recuperação profunda de HBB (modelos celular/molecular/HbF, amostras), G6PD, CYP clínico e ABO independente/contextualizado. M4: DM2 e prevenção; anemia diferencial ainda draft, conforme revisão específica. M5: audiovisual/3D/gestos, unificação visual. M6/M7: validação científica e presencial.
- Sem novas gravações, modelos GLB ou áudio nesta etapa. A arquitetura não oferece diagnóstico ou recomendação individual.

## Fundamentação

NHLBI: https://www.nhlbi.nih.gov/health/sickle-cell-disease/causes e https://www.nhlbi.nih.gov/health/sickle-cell-disease/sickle-cell-trait. Ministério da Saúde: https://www.gov.br/saude/pt-br/assuntos/pcdt/d/doenca-falciforme/view (PCDT 2024). O padrão A/S é simplificado, pós-primeira infância e sem transfusão recente; não representa todas as hemoglobinopatias. HbAS não equivale à anemia falciforme; HbSS não permite prever gravidade individual. Material para revisão, não aprovação profissional.
