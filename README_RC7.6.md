# Genesis Lab RC7.6 — Um laboratório, uma experiência

Base RC7.5. Motor genético, regras clínicas, dados, modelos, leitura de placas e inicializador não modificados. Nenhuma dependência nova.

## Mudanças
- Clínica: calibração de área e pinça usando `Interaction.Calibration` e `Interaction.PinchProfile`; amostras temporárias, sem gravação de posições ou imagens; pausa do despachante clínico durante o ajuste; tempo máximo de 30 s; cancelamento, padrão e saída por permanência de 1,5 s em alvo explícito. Configuração compartilhada na mesma sessão do navegador.
- Menu da visita: quatro categorias consistentes com a clínica (Interação, Dra. Nexo, Ciência e limites, Apresentador). Som e pausa da animação deixam a área principal; ouvir novamente permanece contextual. Modal e painel não são exatamente o mesmo componente.
- Clínica: fundo protetor impede clique atravessar menu, Escape, ciclo de Tab e ações de recuperação local do controle e retorno imediato a mouse/teclado. Recuperar controle não reinicia a câmera física.
- Centro: organização mais compacta e seis ações principais visíveis em 1280 × 720 no cenário de família testado; fontes permanecem disponíveis.

## Executar
`bash iniciar.sh` ou `bash iniciar.sh --no-camera`.

## Testes
- `bash iniciar.sh --test` — 119 testes.
- `node tools/test_rc76_calibration.js` — 23 verificações.
- `node tools/test_rc71_input.js`, `node tools/test_m5_input.js`, `node tools/test_rc6_orbit.js`, `node tools/test_rc74_voice.js` — 18, 26, 142, 29 verificações.
- `python tools/browser_rc76.py` — 7 cenários, 4 resoluções; calibração via polling sintético, cancelamento e padrão, recuperação, proteção de cliques, seis alvos principais em 720p.
- `python tools/browser_rc76_menu.py` — 6 verificações, incluindo recuperação do perfil de exemplo no modo original.
- `python tools/browser_mission.py --core` — 40 verificações e 48 de layout.
- `python tools/browser_rc73.py`, `python tools/browser_rc75.py`, `python tools/browser_rc75_shortcuts.py` — seis casos clínicos, 92 verificações de layout, sem erros JavaScript nas suítes focadas.

## Limites
Chromium executado com DOM real, ponte HTTP e armazenamento de teste. O controle físico não foi comprovado, nem todos os percursos exclusivamente por gestos. A regressão integral histórica não foi executada. Seletores antigos do menu plano e de botões de pausa/som devem ser adaptados. Não substitui a voz neural nem reformula as ilustrações científicas. A RC8 ainda depende de qualidade artística e validação presencial.
