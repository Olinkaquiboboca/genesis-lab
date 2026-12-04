# M7 — roteiro de homologação presencial (a executar)

**Prévia M7, não liberada.** Abra `operacao/painel.html` para registrar as observações e leia `README_M7.md` para o monitor de 60 minutos. Antes de apresentar a visitantes, obter revisão clínica/didática humana das seis estações e das falas. Consultar `validation/clinical/m6-claims.md` e `m6-acceptance.csv`. Não recolher DNA, sintomas reais, nomes ou imagens de visitantes. Usar exclusivamente dados fictícios.

1. Em uma pasta nova, iniciar `bash iniciar.sh`; confirmar que o setup ocorre antes do servidor e que a câmera funciona. Depois de preparar a visão, repetir sem rede e verificar que não baixa novamente. Testar `bash iniciar.sh --no-camera` como contingência. Não executar dois servidores com câmera.
2. No notebook e TV, registrar resolução, zoom, navegador, CPU e memória. Abrir `/journey-classic` diretamente e verificar o modo e console CSP. Criar família, entrar em Casos clínicos, voltar à visita original e retomar; recarregar e verificar os resultados. Repetir com histórico indisponível, sem apagar dados sem consentimento.
3. Testar as 12 placas (três leituras por placa), duplicata e perdas de mão. Verificar apontamento, pinça, duas pinças, arraste ABO, joinha, rolagem, mouse, teclado, áudio e pausa. Confirmar zero registros em pessoa errada. Fazer 10 resets entre sessões e ensaio de 60 minutos com visão e 3D ativos.
4. Concluir as seis estações ao menos uma vez, incluindo AA/AA com referência Ravi, HbF/oxigenação sem alteração de resultados, G6PD com Maya, CYP com Ivo, DM2 sem diagnóstico automático, ABO sem autorização transfusional e anemia diferencial sem indicação genérica de ferro. Revisar legibilidade a 720p e Full HD, sons e fallback. Não interpretar o teste como validação clínica.
5. Após aprovação de conteúdo, testar com visitantes voluntários, sem dados de saúde ou identificação. Registrar código anônimo, modo, duração, número de tentativas, necessidade de ajuda, compreensão em pergunta aberta e impressão da experiência. Priorizar casos de diagnóstico, prevenção e tratamento, sem forçar cada visitante a percorrer as seis estações.

Metas iniciais (não resultados): ≥80% concluem investigação rápida em até 5 min sem ajuda de conteúdo; ≥80% explicam uma relação entre evidência e cuidado; ≥90% dos gestos em até duas tentativas; 100% das evidências na pessoa correta, zero falhas críticas. Informar denominadores e condições. Se houver falha P0/P1, corrigir e repetir, não declarar homologação.

| Estação | Pergunta aberta |
|---|---|
| HBB | Por que ter a variante não permite prever a gravidade? |
| Anemia | Por que duas pessoas cansadas podem precisar de investigações diferentes? |
| G6PD | Por que o DNA sozinho pode não bastar? |
| DM2 | Por que histórico familiar não confirma diabetes? |
| CYP | O que falta saber além do perfil genético para discutir um remédio? |
| ABO | Por que o grupo ABO sozinho não autoriza transfusão? |

Diagnóstico portátil (opcional): `python3 tools/diagnostico_local.py . --benchmark --out medicao-notebook.json` (Node necessário para benchmark). Consulte o protocolo M0 para as opções `--prepare-vision` e `--camera`.

## Registro operacional

Após iniciar a visão com sucesso, execute `python3 tools/monitor_m7.py --out ensaio-m7.json` em um segundo terminal, sem iniciar outra instância do servidor. Importe o relatório no painel. O painel não substitui a matriz do M6. Faça um piloto voluntário inicial com pelo menos 12 percursos rápidos e quatro registros por pilar (meta proposta), incluindo desistências. Registre cada tentativa de gesto; mínimo proposto de cinco tarefas por tipo. Exporte o JSON durante o ensaio. Não recolha nomes ou respostas livres com dados pessoais.
