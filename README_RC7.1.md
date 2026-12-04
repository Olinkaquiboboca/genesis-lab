# Genesis Lab RC7.1 — Controle do visitante

Revisão integrada ao projeto real, a partir da RC7.0. Nenhum motor clínico ou genético, dado de paciente, modelo, arquivo de voz ou inicializador foi substituído. Não é a RC8.

## Executar
Extraia, entre em `genesis_lab` e rode `bash iniciar.sh`. Sem webcam: `bash iniciar.sh --no-camera`. Forme a família e abra Casos clínicos. A opção Gestos aparece nos três pontos; a preferência e a calibração vindas da visita original são respeitadas. Se a rota clínica for aberta sem preferência anterior e o servidor informar câmera configurada, o modo é ativado automaticamente. O reconhecimento depende da preparação de visão do projeto original, que pode exigir internet na instalação inicial. Nenhuma dependência nova.

## O que mudou
- A seleção clínica usa o retângulo visual do rótulo de rádio/checkbox. O alvo exato tem prioridade; em área vazia, uma margem de aquisição de 12 pixels CSS só é aceita se houver um único candidato visível. Alvos já adquiridos toleram uma saída de até 28 pixels CSS, sem cruzar outro controle. O limite de deslocamento normalizado da captura clínica foi ajustado de 0,055 para 0,085; o valor padrão da visita original não mudou. São parâmetros de partida, não medidas de precisão física.
- A pinça ainda exige abertura, fechamento e liberação confirmados. A rotação 3D e o transporte da pipeta mantêm a posse exclusiva do gesto. Instrumentos e destinos de transporte não recebem a margem de seleção; a interação exige o destino exato. Um joinha não escolhe respostas ou exames; confirma somente um avanço explicitamente marcado, único e visível, com progresso de 650 ms e rearmamento por mão aberta. Uma classificação transitória como joinha não rouba uma pinça já capturada.
- O contorno indica o rótulo inteiro; o cursor sinaliza alvo e progresso do joinha. O controle bloqueia elementos fora da região modal, ocultos, inertes, desabilitados ou que falham no teste de visibilidade. Não há clique por aproximação sozinho.
- Perda de rastreamento, mudança de opções, aba oculta, troca de cena e entrada manual cancelam capturas. Respostas de polling de uma geração anterior são ignoradas. Estado da câmera/mãos é consultado. Contadores locais, sem armazenamento de imagens ou coordenadas.
- As duas páginas compartilham a validação de perfil e as máquinas de entrada existentes. A volta da clínica recupera a preferência e a calibração da sessão. A calibração continua na visita original; a clínica tem seu próprio adaptador, portanto não se trata de um roteador universal de entrada completo.
- A conclusão aparece antes dos registros detalhados; o teste integral revelou que o botão final do caso anemia ficava abaixo do limite de 720p. Agora é possível encerrar por gesto sem rolagem obrigatória nesse caso. Outros conteúdos detalhados podem exigir rolagem.

## Validação reproduzível
`bash iniciar.sh --test`

`node tools/test_rc71_input.js`

`node tools/test_m5_input.js`

`node tools/test_rc6_orbit.js`

`node tools/test_r52_input.js`

`node tools/test_r53_input.js`

`node tools/test_r54_input.js`

`python tools/browser_rc71.py`

`python tools/browser_rc71_gestures.py`

`python tools/browser_mission.py --core`

As ferramentas de navegador exigem Playwright e Chromium apenas para desenvolvimento. A navegação nativa localhost está bloqueada no ambiente; os testes usam Chromium real, ponte HTTP para o servidor Python e armazenamento de teste. O novo teste de anemia injeta quadros com sequências distintas no endpoint simulado de câmera, percorre o polling do adaptador, não usa mouse nem teclado para o caso e volta ao centro. O caso de anemia ainda usa Íris e Teo como referências independentes, não os irmãos gerados. Os demais cinco casos foram testados em regressão mista (cliques e gestos sintéticos pontuais), não em percursos exclusivamente gestuais completos. O teste da missão original cobre apenas o modo core. As capturas ficam no pacote separado de validação.

## Antes da RC8
É indispensável testar com webcam física no notebook da mostra: taxa real de seleção, tremor, alcance, luz, perda de mão, acionamentos involuntários, precisão da pinça e transporte. Ainda faltam a integração científica dos irmãos, a redução integral do percurso D13, reformulação artística e didática, voz nova, menu global, e avaliação presencial de aprendizado e desempenho. A próxima revisão prevista é RC7.2 (perfis dos irmãos). Nenhuma aprovação presencial é alegada.
