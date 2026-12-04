# Genesis Lab — M3 · Recuperação científica

Prévia de desenvolvimento, baseada no M2. Forme a família na visita original (`bash iniciar.sh`, ou `bash iniciar.sh --no-camera`) e abra **Casos clínicos**. A revisão humana dos roteiros, a integração gestual/audiovisual clínica e a homologação física permanecem pendentes.

## Escopo entregue
- HBB: preservação das regras M2, origens parentais, referência HbSS independente, visualização celular e molecular CPU com controle de escala. A geometria é esquemática: não simula oxigenação, HbF individual, concentração nem gravidade. SVG anterior permanece como fallback. O modelo molecular usa símbolos, não estrutura atômica de hemoglobina. A HbF é abordada qualitativamente, sem cenário interativo próprio.
- G6PD: consulta do contexto e perfil do painel familiar, além de Maya (referência independente XX D/N com transfusão recente). Não se atribui histórico clínico aos irmãos. A atividade pode variar por inativação do X; transfusão recente pode mascarar deficiência. Não se produz medida enzimática nem lista de medicamentos autorizados.
- CYP2C19: Ana e Leo em contexto fictício de síndrome coronariana aguda após intervenção coronária, com clopidogrel em avaliação; Ivo sem indicação apresentada. Leo e Ivo têm o mesmo diplótipo *1/*2, mas decisões diferentes. Ana *1/*1. Os perfis são registros fictícios, não solicitação de teste sem indicação. Não se prescrevem doses, fármacos ou resposta clínica. A bancada original continua disponível na visita original, sem transferência de seus resultados para referências fictícias.
- ABO: anti-A/B a partir do painel original (precursor H assumido), visualizações CPU reaproveitadas e decisão com duas evidências da pessoa certa. Sem inferir RhD, pesquisa de anticorpos ou compatibilidade. A estação é independente do HBB, e a bancada com gestos continua na visita original.
- Diabetes (M4) e diferencial de anemia (M3.6 condicionado à revisão específica) não foram implementados.

## Arquitetura e contratos
A fachada `lab/clinical.py` continua aceitando a API v1 e delega os novos métodos a `lab/clinical_extra.py`; o catálogo HTTP anuncia quatro casos de prévia. HBB conserva a API, regras e chave de armazenamento M2. A camada `case-expansion.js` implementa estado, validação, precedência entre métodos, comparação da procedência, decisão fundamentada e replay para as três novas estações. `case-scenes/expansion.js` contém a vista. `hbb-model.js` usa `SpatialLab.software`, sem dependências adicionais. Os métodos retornam `caseId`, `subjectId`, `sampleId`, `kind`, `method`, `ruleVersion`, `requestId`, `eventId`, `claimIds`, `result`, `limits`, `sourceIds`.

| Caso | Ordem obrigatória | Sujeitos |
|---|---|---|
| g6pd.safety | collection.context → demo → dna.G6PD → care | Alex, Dani, Maya referência |
| cyp.therapy | therapy.context → demo → dna.CYP2C19 → care | Ana, Leo, Ivo referências |
| abo.transfusion | abo.antiA → demo → abo.antiB → care | Alex, Dani |

A sessão M3 `genesis.clinical.m3` guarda apenas eventos, modo, identidade familiar e marcador. A retomada reconstrói as evidências com o servidor; histórico incompatível fica preservado e as novas estações ficam bloqueadas até recarga bem-sucedida ou criação confirmada de nova família. HBB e histórico R95 são separados. A troca de família limpa as três chaves conforme o fluxo original. API não é sistema de prontuário; o controle de sequência e decisões é local, não é uma fronteira de autenticação. Nenhum dado pessoal clínico real deve ser inserido.

As três estações adicionais apresentam um único roteiro de prévia na interface; modos quick/clinical/free são aceitos pelo estado para futura expansão, mas não são três experiências distintas. O HBB conserva suas opções M2. A vista de G6PD e CYP usa diagramas e cartões, ainda sem bancada manipulável específica e sem atuação 3D/narração da Nexo. M5 é responsável por essa integração. A generalização do controlador ainda não inclui HBB e diabetes em um único esquema, e os descritores da API e do catálogo têm duplicação que deverá ser consolidada.

## Referências verificadas
- CPIC G6PD: https://pmc.ncbi.nlm.nih.gov/articles/PMC10281211/ — atividade variável, momento de coleta, limites do genótipo.
- CPIC CYP2C19/clopidogrel: https://pmc.ncbi.nlm.nih.gov/articles/PMC9287492/ — contexto de ACS/PCI e perfis, sem prescrição individual.
- Canadian Blood Services: https://professionaleducation.blood.ca/en/transfusion/clinical-guide/pre-transfusion-testing — ABO, RhD, pesquisa de anticorpos e compatibilidade.
- HBB: referências F2–F4 do M2 preservadas; revisão humana pendente.

## Reprodução
```
bash iniciar.sh --test
python tools/test_m3_cases.py
python tools/test_m2_cases.py
python tools/audit_m2_regression.py
python tools/browser_m3.py
python tools/browser_m2.py
python tools/browser_mission.py
```

## Resultados
106 testes Python passaram (102 anteriores + 4 novos), 46 suítes JavaScript passaram, 36 famílias, 576 consultas M3, 324 percursos simulados e 6052 verificações M3. O teste M2 passou novamente (108 percursos, 4698 verificações; navegador HBB passou antes dos refinamentos finais), auditoria original 936 asserções. O navegador M3 percorreu as três novas estações, rejeitou evidência da outra pessoa, reconstruiu as três sessões e alternou escalas HBB. 48 verificações de largura em quatro resoluções e verificações do botão de avanço a 720p. Zero erros JavaScript registrados no roteiro M3. O teste usou DOM real, ponte para servidor HTTP real e armazenamento simulado; não prova funcionamento nativo da CSP e do armazenamento, nem desempenho físico. Sem testes com visitantes ou aprovação profissional. A suíte de navegador legado final está registrada separadamente, sem extrapolar resultados anteriores.

Regressão final da missão rápida original: aprovada, 49 verificações de percurso, 51 de layout e zero erros JavaScript, incluindo a segunda família por gestos sintéticos. Visita clássica e exploração livre integrais não foram repetidas no M3 (relatório M2 histórico). O inicializador e os módulos científicos originais permaneceram intactos.
