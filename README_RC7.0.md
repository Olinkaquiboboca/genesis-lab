# Genesis Lab RC7.0 — retorno ao projeto principal

## Escopo
Integração inicial da estrutura visual do Studio D13 à RC6. É uma revisão executável do projeto principal, não outro HTML independente e não a RC8. A visita original, as seis investigações, os motores científicos e os formatos de sessão foram mantidos. A interface não modifica o resultado dos exames, a composição da família ou os critérios de decisão.

## Executar
Extraia o ZIP, entre na pasta `genesis_lab` e execute `bash iniciar.sh`. Para inspeção sem webcam, `bash iniciar.sh --no-camera`. Abra a visita original, forme a família, entre em Casos clínicos. A rota `/clinical` exige família previamente formada. O inicializador é o mesmo da RC6: a primeira preparação da visão pode exigir internet; não há nova dependência de execução.

## Mudanças perceptíveis
- Centro clínico com as seis investigações classificadas por aplicação (diagnóstico, prevenção, tratamento e segurança). Miniaturas raster/projeções dos recursos científicos existentes. Os retratos são recortes da primeira imagem dos sprites originais CC0 e correspondem aos avatares retornados pelo servidor, não a genótipos inferidos visualmente.
- Retratos de Alex e Dani no centro e nas fichas das pessoas da família; referências clínicas continuam explicitamente independentes. Não há troca artificial dos genótipos nem substituição de Íris e Teo pelos irmãos.
- Cabeçalho menor, indicador de interação quando os gestos estão ativos, progresso agrupado em Investigar / Decidir / Descobrir. As etapas científicas e ações subjacentes continuam as da RC6. Nenhuma alegação de que o fluxo já caiu para nove ações.
- Menu superior direito com Interação, Dra. Nexo, Ciência e limites e Apresentador. Controles de voz, sons e pausa foram transferidos para esse menu. Repetir fala e ajuda contextual continuam ao lado da Nexo. O menu bloqueia interações com o conteúdo de fundo, fecha com Esc e possui diagnóstico real de câmera/mãos/placas (endpoint de leitura).
- Alvos principais maiores, contraste de foco e área das evidências revisados. Nos casos de até quatro fichas, todas aparecem sem rolagem interna. Coortes maiores ainda possuem navegação de fichas.
- O adaptador de gestos preserva o funcionamento existente, limpa a captura ao abrir/fechar opções e mantém feedback no cabeçalho. Isso NÃO equivale à unificação de entradas ou à validação da webcam física.
- Nenhum SVG novo. Os mecanismos SVG legados permanecem onde necessários para não quebrar a RC6; substituição seletiva planejada para a fase visual.

## Verificação reproduzível
`bash iniciar.sh --test`
`node tools/test_m5_input.js`
`node tools/test_rc6_orbit.js`
`node tools/test_rc4_bench.js`
`python tools/browser_rc70.py`
`python tools/browser_mission.py --core`

As duas últimas ferramentas exigem Playwright e Chromium para desenvolvimento, não para execução do projeto. O Chromium deste ambiente bloqueia HTTP localhost nativo: testes via DOM real, ponte para servidor HTTP e armazenamento de teste. Não foram realizados testes físicos de câmera ou testes de compreensão de visitantes. O teste da missão original usou o modo core (não inclui a segunda família / trecho gestual adicional).

## Critérios ainda abertos
RC7.1: entrada compartilhada, seleção assistida, percurso exclusivamente gestual e teste físico.
RC7.2: contextos clínicos compatíveis com os irmãos (sem inventar alelos, sintomas ou deduzir doença pelo pequeno painel).
RC7.3: incorporar de fato o fluxo curto e as interações/ilustrações do piloto D13; revisar visual científico.
RC7.4: nova voz natural, áudio offline e comportamento da personagem.
RC7.5: adaptação das outras cinco estações.
RC7.6: opções compartilhadas entre visita original e clínica, operação e acessibilidade.
RC7.7: limpeza final, otimização e critérios de lançamento.
RC8: candidata a teste presencial rigoroso, não declarada pronta sem validação no equipamento.
