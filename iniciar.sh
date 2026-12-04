#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
export PYTHONDONTWRITEBYTECODE=1
BASE_PY="${GENESIS_PYTHON:-python3}"
VISION_PY=.venv/bin/python
# Validate the actual local installation, not just the presence of a folder.
vision_ready() {
  [[ -x "$VISION_PY" ]] || return 1
  "$VISION_PY" -c 'import cv2; from experience.vision.mediapipe_adapter import Recognizer; assert hasattr(cv2,"aruco"); r=Recognizer(); r.close()' >/dev/null 2>&1
}
setup_vision() {
  if vision_ready; then
    echo 'Visão: dependências e modelos locais prontos. Nenhum download necessário.'
    return 0
  fi
  echo 'Visão: preparando dependências e modelos locais antes de abrir o servidor...'
  if ! command -v "$BASE_PY" >/dev/null 2>&1; then echo 'Python 3 não encontrado.' >&2; return 1; fi
  "$BASE_PY" -c 'import sys; assert (3,9)<=sys.version_info[:2]<=(3,12), "Use Python 3.9–3.12 (Ubuntu 24.04: 3.12)"' || return 1
  if [[ ! -x "$VISION_PY" ]]; then "$BASE_PY" -m venv .venv || return 1; fi
  "$VISION_PY" -m pip install -r requirements-vision.txt || return 1
  vision_ready || { echo 'Os recursos de visão não inicializaram após a instalação.' >&2; return 1; }
  echo 'Visão: modelos locais e ArUco inicializados.'
}
if [[ "${1:-}" == --setup-vision ]]; then
  setup_vision || { echo 'Falha na preparação da visão. Verifique a rede e o pacote python3-venv.' >&2; exit 1; }
  echo 'Configuração concluída. Execute bash iniciar.sh para abrir o servidor com câmera.'
  exit 0
fi
# Manual, help and unit-test modes must remain usable offline without vision.
if [[ -n "${GENESIS_PYTHON:-}" ]]; then PY="$BASE_PY"; elif [[ -x "$VISION_PY" ]]; then PY="$VISION_PY"; else PY=python3; fi
if [[ "${1:-}" == --test ]]; then shift; exec "$PY" -m unittest discover -v "$@"; fi
manual=false
for arg in "$@"; do case "$arg" in --no-camera|--help|-h) manual=true;; esac; done
if [[ "$manual" == false ]]; then
  setup_vision || { echo 'Servidor não iniciado: a preparação da câmera falhou. Tente novamente ou execute bash iniciar.sh --no-camera.' >&2; exit 1; }
  PY="$VISION_PY"
fi
if ! command -v "$PY" >/dev/null 2>&1; then echo 'Python 3 não encontrado.' >&2; exit 1; fi
exec "$PY" -m lab.server "$@"
