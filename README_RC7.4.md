# Genesis Lab RC7.4 — Nexo: voz e comportamento

## Estado real
RC7.3 como base. Esta revisão prepara a substituição vocal, mas **não contém nova voz neural ou gravação humana**. A conexão a Hugging Face falhou (DNS), e Piper não estava instalado no ambiente. A voz antiga de eSpeak permanece disponível somente por escolha explícita. A fonte automática procura primeiro gravações do pacote opcional e depois voz local pt-BR do navegador; não usa vozes remotas nem recorre automaticamente à antiga. Se não houver voz, mantenha as legendas. A qualidade da voz local depende do equipamento, não foi ouvida neste ambiente. A síntese local usa boca em repouso, sem falsa sincronização labial; gravações têm envelope de amplitude, não visemas.

## Uso
`bash iniciar.sh` ou `bash iniciar.sh --no-camera`. Na clínica, ⋯ > Dra. Nexo: ativar voz, selecionar fonte, outra voz local (quando disponível), volume, ouvir orientação. Na visita original, ⋯ > Configurar voz da Nexo. As preferências são compartilhadas por armazenamento local do mesmo navegador/origem. A navegação não espera a fala terminar. Abrir opções, trocar de contexto, desativar áudio ou ocultar a aba interrompe a fala. A Nexo do caso piloto tem quatro falas curtas revisadas e indicações visuais de reação; não há novas animações corporais.

## Produção opcional de voz offline
Em outro ambiente com FFmpeg, prepare um roteiro:

```bash
python tools/build_rc74_voice.py --list --pilot > roteiro-piloto.json
python tools/build_rc74_voice.py --list > roteiro-completo.json
```

Grave as frases com autorização da pessoa e nomeie cada arquivo com a chave do JSON (ex.: `6e479d9c695c67d6.wav`). São aceitos WAV, MP3, OGG e M4A. Importe o pacote:

```bash
python tools/build_rc74_voice.py --recordings /caminho/gravacoes --name 'Nexo gravada' --credit 'Créditos e autorização da voz'
```

Alternativamente, em ambiente de produção com `piper-tts` instalado e um modelo ONNX pt-BR local com licença apropriada (e seu arquivo .onnx.json adjacente):

```bash
python tools/build_rc74_voice.py --pilot --model /caminho/voz.onnx --name 'Nexo neural' --credit 'Modelo, autor e licença'
```

A opção `--pilot` restringe o pacote a quatro falas. Cada execução substitui o pacote opcional por aquele que acabou de ser preparado. O importador normaliza o volume, calcula o envelope para a boca e escreve o índice em `nexo-voice.js`; reinicie a página/servidor após a produção. O navegador toca os MP3 locais, sem dependências novas de execução. Revise as amostras e pronúncias antes de distribuir. O catálogo estático de 143 frases não garante cobertura de falas dinâmicas. O ramo de geração Piper não foi executado aqui. O teste de importação usou uma fixture antiga descartada, não uma fala aprovada.

Referências de implementação: https://developer.mozilla.org/en-US/docs/Web/API/SpeechSynthesis ; https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/CLI.md .

## Testes
`bash iniciar.sh --test` (119); `node tools/test_rc74_voice.js` (29); `node tools/test_nexo.js` (60, com fonte antiga explicitamente selecionada); `node tools/test_r58_nexo.js` (229); `node tools/test_r88_dialogue_audio.js` (36); `node tools/test_rc71_input.js` (18); `node tools/test_rc6_orbit.js` (142); `python tools/browser_rc73.py` (20 layouts e percurso piloto); `python tools/browser_rc74.py` (menu e ausência de voz local simulada, preferências). Não foi executada a bateria completa das seis estações, nem a visita original integral no navegador, nem a webcam física. Sem avaliação de naturalidade sonora, sem validação com visitantes. A opção de voz local é alternativa, não garantia de naturalidade.
