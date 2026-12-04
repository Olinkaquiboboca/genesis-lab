# Genesis Lab RC8 — candidata ao teste presencial (não homologada)

Base: RC7.7. Não é uma versão aprovada para uso público. O motor genético, as regras clínicas, os modelos e o inicializador são preservados.

## Alterações
- Centro clínico com seis ações principais e um botão que revela os demais modos e referências. Os modos secundários permanecem disponíveis; sua visibilidade é mantida durante a navegação da página.
- Retratos em enquadramento aproximado, utilizando os mesmos sprites originais; nenhuma mudança de identidade. Miniatura HBB usa a geometria celular existente.
- Diabetes: recrutamento ilustrativo do GLUT4 para a membrana com resposta habitual/reduzida; animação não bloqueante de 450 ms. Não é uma estimativa do perfil individual dos irmãos.
- ABO: pipeta e ações de aplicação pendentes antecedem os resultados anteriores; revisão e orientação permanecem disponíveis. A segunda aplicação não precisa de rolagem no percurso de teste a 1280 × 720.
- Testes de gestos sintéticos para os seis casos, incluindo seleção de modos avançados, arraste da pipeta e perda do rastreamento sem gravar exame. Não testa reconhecimento físico.

## Executar

```bash
bash iniciar.sh
# alternativa manual
bash iniciar.sh --no-camera
```

A instalação inicial da visão pode exigir internet. Prepare as dependências e teste o equipamento desconectado antes da mostra. Consulte `VALIDACAO_PRESENCIAL_RC7.7.md`, que contém os critérios para a RC8.

## Reproduzir testes desta candidata

```bash
bash iniciar.sh --test
node tools/test_rc71_input.js
node tools/test_rc76_calibration.js
node tools/test_rc74_voice.js
node tools/test_rc6_orbit.js
node tools/test_m5_input.js
python tools/browser_rc8_map.py
python tools/browser_rc8_gestures.py
python tools/browser_rc77_gestures.py
python tools/browser_rc73.py
python tools/browser_rc75.py
python tools/browser_rc76.py
python tools/browser_mission.py --core
```

Testes de navegador requerem Playwright e Chromium (caminho `/usr/bin/chromium` nos roteiros); utilizam DOM real, servidor Python por ponte HTTP, armazenamento de teste e, nos testes gestuais, quadros sintéticos enviados via polling. Alguns testes de interfaces históricas precisam abrir Outros modos e referências antes de acessar botões secundários. Não foram homologados nesta rodada.

## Pendências explícitas
- Nenhuma gravação neural/humana nova. A fonte automática mantém legendas se não houver áudio local adequado. `python tools/build_rc74_voice.py --list` lista o roteiro e identificadores; o construtor opcional importa gravações licenciadas. Não inclua áudio de terceiros sem autorização.
- Câmera física, fluidez e estabilidade no notebook/TV da mostra, naturalidade vocal e entendimento por visitantes não foram avaliados.
- A direção artística ainda é esquemática; não há novos modelos, ilustrações anatômicas externas ou imagens geradas por IA. Revisão científica humana pendente.
- As seis rotas testadas são os percursos principais especificados nos scripts, não todas as combinações de modos, famílias e eventos físicos.
