# Mapa de arquitetura — base real RC8 e migração

## Runtime existente (não reorganizar fisicamente antes de mapear imports, URLs e testes)
```
genesis_lab/
├── iniciar.sh                # setup visão, teste e servidor
├── requirements-vision.txt   # NumPy 1.26.4, OpenCV contrib 4.11, MediaPipe 0.10.21
├── data/                     # catálogo, extensão, knowledge
├── genesis/                  # base de herança
├── genesis_r3/               # motor, linkage, science
├── genesis_r4/               # Engine ativo, ciência
├── experience/vision/        # MediaPipe adapter, placas ArUco
├── lab/
│   ├── server.py             # HTTP local, catálogo, família, exame, static allowlist
│   ├── camera_device.py      # abrir/diagnosticar dispositivos
│   ├── ux_camera.py          # cursor_frame, StablePointer, CameraFeed
│   ├── ux24_camera.py        # SharedCamera, PlateGate, scan lease
│   ├── clinical*.py          # regras, anemia, DM2, extra, família fictícia
│   ├── clinical_cases.json, dm2.json
│   ├── assets/              # catálogo, Nexo GLB, MP3 legados, SFX WAV, visual PNG
│   └── web/                 # HTML/CSS/JS sem build obrigatório
├── operacao/                # painel do apresentador
├── tests/                   # unittest
├── tools/                   # testes JS, Playwright Python, builders e auditorias
└── validation/              # evidências anteriores (não aprovação física)
```

## Fluxo real
`iniciar.sh` → `python -m lab.server` → `ThreadingHTTPServer` em 127.0.0.1:8001 (porta configurável) → `SharedCamera.start`. `SharedCamera.run` usa `open_capture`, `Recognizer`, `Reader`, `PlateGate`, `StablePointer`, `CameraFeed.publish`/`snapshot`; leases distinguem leitura de placas. `GET /api/ux-hand` (ou `?scan=1`) entrega estado, seq, x/y normalizados, ratio e gesture quando presentes. `GET /api/clinical/v1/diagnostics` não muda lease. `GET /api/catalog`, POST `/api/family`, `/api/conceive` e `/api/clinical/v1/exam` validam input e identidade; `GET /api/clinical/v1/cases`, `/sources`, `/health` registram manifesto. `server.py:conceive` usa `genesis_r4.Engine`, seed hexadecimal de 32 caracteres e pais do catálogo; `appearance` usa hash estável separado do genótipo. `clinical_family.exam` reconstrói identidade, rejeita incompatibilidade e produz resultados de roteiro; histórico replay continua separado de dados medidos. HTML `/`, `/journey`, `/clinical` e JS em allowlist; **adicionar arquivo JS, vídeo, imagem ou áudio requer atualizar rota MIME/allowlist e testes**, sem abrir acesso arbitrário a diretórios. Cabeçalhos CSP/Host/Origin preservados.

| Domínio | Caminhos a abrir primeiro | Risco / integração |
|---|---|---|
| Herança | `genesis_r4/engine.py`, `genesis_r3/engine.py`, `science.py`, `lab/server.py` | não reescrever probabilidades/seed/aparências |
| Visão | `experience/vision/mediapipe_adapter.py`, `plates.py`, `lab/camera_device.py`, `ux_camera.py`, `ux24_camera.py` | medir timestamps, lease, perda, velocidade, FPS sem interferir em placas |
| Entrada | `lab/web/interaction.js`, `clinical-input.js`, `app.js` | `Gate`, `Advance`, `Transfer`, `PinchProfile`, `Calibration`; entradas comuns, adaptadores duplicados |
| Estado da visita | `lab/web/app.js`, `mission.js`, `lab-route.js`, `visitor-guide.js`, `ledger-r18.js` | placas, irmãos, localStorage; mapear as chaves reais |
| Estado clínico | `case-session.js`, `case-storage.js`, `case-registry.js`, `clinical-ledger.js`, `case-view.js`, `clinical-shell.js`, `clinical-guard.js` | registro idempotente e replay; preservar regra e histórico; verificar operações agrupadas |
| Casos | `clinical.py`, `clinical_extra.py`, `clinical_family.py`, `clinical_anemia.py`, `clinical_dm2.py`, `case-scenes/{anemia-story,family-story,hbb,expansion,dm2}.js`, `case-expansion.js` | dado fictício vs inferência; caminhos compactos/legados |
| Arte/3D | `bench-3d.js`, `clinical-models.js`, `clinical-orbit.js`, `clinical-optics.js`, `clinical-stage.js`, `clinical-portraits.js`, `illustrations.js`, `molecules.js`, `shared-bench.js`, `nexo-3d.js`, `lab/assets/cast-r13.json` | preservar GLB e catálogo; performance CPU; arte separada de evidência |
| Narração/feedback | `nexo-voice.js`, `mission-audio.js`, `mission-dialogue.js`, `case-dialogue.js`, `doctor-guide.js`, `tools/build_rc74_voice.py`, `tools/import_lab_sound.py` | texto é chave atual de áudio; migrar com compatibilidade; pack natural vazio |
| UI | `clinical.html`, `index.html`, `case.css`, `style.css`, `operacao/` | foco, alvos, menu, ações críticas e fallback |

## Arquitetura alvo (conceitual; não promessa de arquivos existentes)
```
CameraSource → FrameQuality/Time → Stabilizer → GestureIntent
                                               ↓
Mouse/Keyboard/Touch ───────────────────────→ IntentRouter
                                               ↓
                         SceneController ←→ TargetRegistry
                              ↓                     ↓
                     ClinicalDomain/Exam API    FeedbackBus
                              ↓                  ↙  ↓  ↘
                       Evidence/Replay         visual som Nexo
```
- `Frame`: seq monotônica, timestamp monotônico local, present, qualidade (quando disponível), raw/smooth xy, ratio, fonte; nenhuma imagem ou landmarks persistidos. `Intent`: FOCUS, SELECT/CONFIRM, BACK, CANCEL, MANIPULATE_START/MOVE/END, TRACKING_LOST, OPEN_OPTIONS. Idempotência por seq; monotonicidade e validade de alvo. Foco não altera domínio; confirmar só se válido, cancelamento não grava. Um controlador possui captura e roteia modal/scene, sem sintetizar clique duplicado.
- `Scene`: id, phase, subject IDs, visual content, primaryAction, target list, caption/cue, explanation, optional details, return route. Referências não são dados do indivíduo. Separar UI e estado clínico existente; não duplicar regra médica no JS. State transition table documentada e testada. Eventos de feedback emitidos após sucesso confirmado no domínio, não antecipar gravação. Replay independente de áudio/animação.
- `Asset`: id, tipo, caminho local, fonte/licença, alterações, atribuição, tamanho, origem científica, fallback, hash. `VoiceCue`: id estável, texto pt-BR, áudio, envelope, duração, revisão, licença. `NarrationController` cancela pela mudança de scene/cue e respeita mute/volume, evita overlap.
- Migração em corte vertical: G1 estabilizar entrada compartilhada sem mudar API desnecessariamente; G2 contrato voz; G3 piloto; G4 reaproveitar shell; G5 limpeza baseada em grafo + provas. Manter HTML e rotas antigos até regressão validada. Não introduzir webpack/React só por referência de design.
