# Genesis Lab R51 — roteiro de aprovação presencial

O R51 é candidato a demonstração, não uma versão certificada para o evento. Execute no mesmo notebook, TV, webcam e iluminação que serão utilizados na mostra. Não confunda milhares de verificações geométricas com milhares de testes de visitantes.

## Antes de abrir ao público

1. Descompacte, execute `bash iniciar.sh` e acesse `http://127.0.0.1:8001/` no Firefox. Confirme que a experiência abre sem internet. Rode `bash iniciar.sh --test` para os testes do núcleo.
2. Instale a visão uma vez com `bash iniciar.sh --setup-vision`; reinicie normalmente e abra Opções → Diagnóstico da câmera. Confira os estados reais. Teste joinha em ação única, tentativa de joinha nas quatro alternativas (não deve escolher), pinça, perda da mão e rearmar. Confirme que o rastreamento funciona com sua instalação local de dependências opcionais, usando as placas reais, não apenas o modo manual. Teste as duas placas diferentes e a rejeição de duplicatas. Teste mãos de pessoas distintas, com a iluminação real, sem mudar a câmera de lugar durante a prova.
3. Faça cinco sessões completas da visita guiada, da formação da família até a síntese das duas investigações. Não explique os controles antecipadamente; observe onde o visitante hesita. Registre duração, ações inválidas, pedidos de ajuda, compreensão da tipagem e do papel do CYP2C19. Meta inicial proposta: percurso em até 5 minutos, sem ajuda para os controles essenciais. Depois teste o modo livre com três visitantes. Ajuste as metas após observação real; não há estudo de usabilidade concluído.
4. No campo 3D, gire, aproxime, acompanhe uma célula e retorne à investigação. Compare qualidade leve e alta. Observe o custo de desenho mostrado na cena e o comportamento efetivo: sem congelamentos, atraso excessivo ou cliques perdidos. Como alvo inicial, procure 30 quadros/s durante interação, com latência percebida inferior a 200 ms. Custo JS abaixo de 33 ms sozinho não comprova esse alvo; examine a taxa de quadros no painel de desempenho do navegador.
5. Teste a recuperação: recarregar a página, sair de uma investigação, voltar pelo mapa, desativar a câmera e usar mouse/teclado, simular falta de GPU e retornar ao percurso 2D. O mapa guarda contexto na sessão, não após recarregar.
6. Execute durante pelo menos 45 minutos com TV conectada. Observe temperatura, uso de memória, travamentos, atraso da câmera e recuperação. Peça a três pessoas que não conhecem o projeto para explicar a diferença entre resultado genético, reação simulada e referência didática.

## Critérios propostos de decisão

- **Aprovado para 3D opcional:** cinco sessões consecutivas sem falha bloqueante, rastreamento utilizável, resposta visual confortável e caminho 2D sempre acessível.
- **Usar 2D como padrão:** atraso perceptível, travamentos, perda frequente da mão ou GPU não confiável. O modo manual deve permanecer disponível.
- **Bloquear apresentação:** falhas na leitura das duas placas sem alternativa operacional, resultados alterados ao navegar, impossibilidade de reiniciar, ou textos cortados na resolução real.

As metas acima são escolhas de engenharia para uma primeira rodada, não medições já realizadas. Registre duração, erros, FPS observado, tempo de resposta e feedback de cada sessão.

## R42 — prova específica da mão e da inatividade

- No equipamento real, calibre os dois pontos e use os quatro cantos da TV. Teste pessoas de diferentes alturas e distâncias; ajuste a câmera antes de recalibrar.
- Faça 20 seleções intencionais e 20 tentativas de interrupção (retirar a mão, deslocar durante pinça, cruzar outra mão, manter pinça, apresentar placa). Registre acertos, falsos acionamentos e tempo. Meta proposta: pelo menos 18/20 acertos e zero acionamentos involuntários.
- Em 3D, compare rotação e zoom gestual com os botões; se inclinar a mão causar zoom indevido, use os botões.
- Aguarde 5 minutos em resumo completo e confirme aviso aos 4:30, cancelamento voluntário e retorno à recepção. Repita em resumo parcial ou investigação em curso e confirme que as amostras permanecem.
- O modo sem câmera é a alternativa operacional; as dependências devem estar instaladas antes do evento. O modelo `.task` é opcional no backend Hands padrão.

## R44 — aprovação da bancada e câmera

1. Encerre outras instâncias e aplicativos que usam a webcam. Execute `bash iniciar.sh --camera-check`. O diagnóstico deve receber um quadro; se não receber, registre todo o JSON, não confunda o carregamento do MediaPipe com a captura.
2. Na visita guiada, com câmera ativa, peça a uma pessoa que pegue a pipeta, transporte e solte sem instrução verbal extra. Observe se o destaque e a frase são suficientes. Faça quatro aplicações válidas, duas em cada irmão, e confira o resumo.
3. Repita com perda da mão, soltura sobre o campo incorreto, permanência de pinça por mais de 9 segundos, Escape e troca de tela. O número de evidências não pode crescer durante nenhum transporte cancelado.
4. Repita com mouse, teclado e joinha. Registre se a instrução muda de acordo com a disponibilidade de câmera. Nenhuma modalidade deve exigir reiniciar a família.
5. Meta proposta: pelo menos 9 de 10 transferências intencionais na primeira tentativa, nenhum registro em 10 cancelamentos deliberados, e retorno à tarefa sem ajuda. Se não alcançar, prefira a interação direta por mouse ou o joinha até calibrar e corrigir.

A execução automatizada não confirma essas metas presenciais. A captura física, o desempenho Intel UHD e a precisão do rastreamento seguem pendentes.

## R45 — Farmacogenômica e retorno contextual

1. Com a câmera física, aplique ADP ao ponto comum A+B. Confirme que um único gesto gera uma única ação. Repita com mouse e teclado.
2. Pegue o metabólito ativo, solte em A e confirme que nenhuma referência muda. Em seguida solte em B: a via P2Y12 da referência B fica inibida.
3. Reaplique ADP e confirme a diferença ilustrativa. Peça ao visitante explicar, com suas palavras, por que o mesmo sinal produz resultados diferentes nas referências. Não confunda o experimento de referência com o resultado genético dos irmãos.
4. Abra o vaso pelo menu Por quê? na conclusão da tipagem. Gire, abra Mais controles, altere a perspectiva e volte à visita. Verifique se os resultados permanecem iguais.
5. Cronometre a visita com pessoas que nunca usaram o programa. Anote dúvidas, tentativas inválidas, perdas de rastreamento e necessidade de ajuda. Não certifique o equipamento apenas pela aprovação sintética.

## R51 — estabilidade de movimento e guia

Com a câmera real, abra **Opções → Treinar a pinça**. Mova a mão inteira (não somente o indicador), espere o contorno verde, feche e abra a pinça. Teste os dois lados, o botão de concluir e os menus. Depois faça a tipagem com arraste, mantendo a pinça até a região verde, e soltando-a sem deslocar a mão. Em diagnóstico, observe a razão da pinça: fechamento <= 0,27 e abertura >= 0,43. Se houver falha, anote o estado, o dispositivo e a razão com a mão aberta e fechada. Teste novamente após calibração; confirme que a mão não sai do campo nas bordas. Não altere permissões indiscriminadamente nem execute como root.

Peça a três visitantes para realizar o percurso sem explicação prévia. Confirme se a fala da Dra. Nexo e os resultados visuais bastam para entender o fenômeno. Registre as dúvidas e a proporção de cliques/arrastes válidos. Os ensaios sintéticos não substituem essa prova.


## R52 — guia e treino de transporte

- Em Opções, ative a voz com mouse ou teclado uma vez; ouça uma fala inteira, avance durante outra fala e confirme que a anterior para. Teste desativar a voz. A fala é sintetizada e local; não deixe competir com os apresentadores.
- Toque no retrato da Nexo: a linha de demonstração não pode aplicar o reagente por conta própria. Teste também em modo de movimento reduzido.
- Faça o treino de pinça: selecione os dois alvos, pegue a pipeta, solte fora, repita e solte no alvo. A tela deve confirmar apenas a soltura válida.
- Com a webcam real, faça 20 cliques em alvos alternados e 10 transportes. Registre quantos foram concluídos na primeira tentativa, quantos foram cancelados e qualquer acionamento indevido. Verifique as mãos em diferentes posições, com luz da sala e na distância de apresentação. Não considere a interação validada se houver aplicação na amostra errada.
- Se a pinça for difícil, calibre a área da mão e use mouse/teclado como alternativa. Não prometa operação autônoma sem ensaio físico.


## R53 — comparação presencial da pinça

Antes da mostra, teste com pelo menos cinco visitantes que nunca usaram o Genesis. Em cada teste, primeiro experimente o padrão e depois **Opções → Sensibilidade da pinça**. Alterne a ordem entre participantes quando possível para reduzir o efeito de prática. Sem salvar vídeos ou coordenadas, anote se concluíram o treino sem auxílio e o número de cancelamentos de pinças já capturadas. Compare também pelo menos três transportes de reagentes; se não houver confiabilidade, use o mouse. O diagnóstico de interação não substitui a observação: não mede tentativas que nunca chegam à captura. Verifique se a Nexo oferece ajuda após duas falhas, se o destino incorreto nunca altera a evidência e se o reset não apaga uma investigação incompleta. Não considere um resultado sintético como validação de webcam.

## R54 — comparação dos dois modos

1. Após confirmar a captura real e calibrar a área e a pinça, realize dez transportes no treino com arraste contínuo e dez com **Transporte em dois gestos**. Alterne a ordem entre participantes. Compare conclusões, cancelamentos e tempo observado; não confunda o teste com aprendizagem científica.
2. No modo em dois gestos, confirme que selecionar a pipeta não muda a amostra; retire a mão brevemente e volte aberta; confirme no destino. Repita mantendo a mão fora por mais de três segundos: a seleção deve desaparecer. Confirme que o joinha não aplica enquanto a pipeta está selecionada.
3. Nas duas calibrações, mantenha a mão sobre Cancelar por 1,5 s. Confirme que sair do botão antes do prazo interrompe a contagem.
4. Selecione a Dra. Nexo na bancada em dois gestos: observe os dois pontos numerados. Compare as instruções na TV com a distância real dos visitantes.
5. Se a operação não for estável, mantenha o mouse disponível para a equipe. Não considere a experiência autônoma aprovada apenas por passar nos testes sintéticos.

## R56 — compreensão por montagem

Protocolo proposto, ainda não executado presencialmente:

1. Com a câmera e TV reais, observe cinco visitantes sem explicação prévia. Registre separadamente se encontram a montagem, selecionam e encaixam sem auxílio e interpretam a comparação. Se a câmera dificultar a operação, permita mouse e registre a troca; não confunda erro motor com erro científico.
2. Peça que testem a peça alternativa e expliquem sem opções visíveis por que anti-A ou anti-B produz grumos quando reconhece o antígeno correspondente. Confira que a família não muda.
3. Na farmacogenômica, peça que distingam transformação do medicamento por enzimas no fígado de ação no receptor P2Y12 e expliquem por que o DNA não garante a resposta clínica.
4. Registre somente contagens anônimas: tempo aproximado, necessidade de ajuda, acerto inicial, revisão após pista e explicação em palavras próprias. Meta provisória: quatro de cinco visitantes concluem cada montagem sem auxílio operacional e explicam o conceito. Compare com R55 em ordem alternada e situações equivalentes, sem concluir eficácia pedagógica apenas por testes computacionais.

## R57 — continuidade e localização da ajuda

Sem explicação prévia, peça ao visitante que encontre a bancada após a tipagem e retorne por pinça. Verifique que a evidência não mudou e que não há ação oculta disparada pelo joinha. No microscópio, peça que use a Nexo para localizar a membrana; no ensaio molecular, observe se compreende a ordem reagente → previsão → aplicação. Registre separadamente dificuldade para localizar a ação, dificuldade motora e interpretação científica. A meta é que pelo menos quatro de cinco visitantes encontrem o caminho sem indicação da equipe; trata-se de uma meta proposta, não de um resultado.

## R58 — comunicação visual e estados do cursor

- Após concluir uma reação molecular, selecione a Nexo. Confirme que a cena recebe destaque e é repetida sem alterar o reagente, a previsão ou as evidências. Teste uma ligação e uma ausência de ligação específicas, se disponíveis na família gerada. Não use a animação como medida de velocidade de ligação.
- Na comparação final das plaquetas, selecione a guia e observe o efeito do mesmo sinal nos dois modelos. Verifique que a explicação não confunde a referência didática com resposta clínica dos irmãos.
- Em treino e bancada, confirme se o visitante diferencia o cursor pronto, o alvo adquirido, a pinça e o destino válido. Registre se precisou de uma explicação prévia. O feedback visual não certifica melhor reconhecimento físico.
- Ative a voz apenas se não disputar com os apresentadores. Confirme volume, inteligibilidade e pronúncia das sete novas falas. Teste também sem som e com movimento reduzido.

## R65 — Do órgão à célula

- Após concluir a investigação genética, abra o percurso e siga fígado → tecido → hepatócito → gene. Compare a navegação com mouse, teclado e pinça física.
- Peça ao visitante para explicar a diferença entre sangue e bile, localizar o DNA e associar enzimas à transformação do medicamento. Verifique que não confunde o desenho com uma imagem microscópica real.
- Retorne ao fígado, troque entre 2D e 3D, reabra o mapa e confirme que a seleção é retomada. Valide o percurso contextual com Nexo e a saída Retomar visita.
- A revisão R65 não está homologada para a mostra: a execução completa do percurso guiado nesta revisão não terminou no limite de execução.

## R66 — Microcosmo hepático

- Confira se o modelo aparece em CPU ou GPU e se os seis seletores realçam a estrutura correta. Compare as versões 3D e 2D e retome o mapa sem perder a câmera.
- Gire e aproxime usando mouse, teclado e pinça física. Teste soltura, mão fora do campo, iluminação da mostra e retorno à vista inicial. Verifique legibilidade a 2–3 metros.
- Peça ao visitante que distinga sangue de bile, DNA de enzima e marcadores CYP de uma representação molecular real. As transições são discretas e as cenas são cortes esquemáticos.
- Homologue no notebook e TV reais; a execução em navegador de desenvolvimento não comprova desempenho na mostra.

## R67 — Biologia em movimento

- Abra o tecido, selecione **Seguir medicamento**, anime, pause, avance, repita e responda à pergunta. Repita no hepatócito e distinga os três símbolos. Peça ao visitante para explicar por que a rota do sangue não é a da bile e por que nem todo medicamento se torna ativo.
- Teste alternância 2D/3D durante uma etapa, retorno à estrutura, saída pelo mapa e troca de pessoa. Verifique que as evidências e a câmera continuam corretas, sem animações da cena anterior.
- Em movimento reduzido, verifique os quadros finais estáticos. Com pinça física, confirme todos os novos botões; no notebook e na TV meça a fluidez e a latência dos controles durante a atividade CPU/GPU. Não considere o desempenho homologado antes disso.

## R68 — Imersão biológica

- Teste a passagem do tecido ao hepatócito pela pergunta correta, e também a navegação sem responder. O movimento não deve começar sozinho. Confirme que **Ver estruturas** restaura a coluna e que a pinça alcança os controles.
- Meça a fluidez no equipamento físico, especialmente em CPU. Registre `uxSnapshot().molecular.performance`, resolução, latência do gesto e comportamento em movimento reduzido. O tempo de desenho não equivale a FPS percebido. Teste GPU e perda gráfica real, não somente eventos sintéticos.
- Peça ao visitante para explicar a distinção entre estrutura observada e modelo esquemático.
