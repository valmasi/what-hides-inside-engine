#!/usr/bin/env bash
# Install render dependencies on a GitHub-hosted Ubuntu runner (never on the owner's laptop).
set -euo pipefail
sudo apt-get update -qq
sudo apt-get install -y -qq ffmpeg espeak-ng libsndfile1 sox >/dev/null
python -m pip install -q --upgrade pip
python -m pip install -q torch==2.9.1 torchaudio==2.9.1 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -q -r requirements.txt -r requirements-voice.txt
python -m spacy download en_core_web_sm -q >/dev/null 2>&1 || true
df -h / | tail -1
nproc; free -g | head -2
