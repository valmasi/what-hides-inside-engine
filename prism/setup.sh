#!/usr/bin/env bash
set -euo pipefail
sudo apt-get update -qq
sudo apt-get install -y -qq ffmpeg fonts-dejavu-core fonts-dejavu-extra espeak-ng >/dev/null
python -m pip install --quiet --disable-pip-version-check 'kokoro-onnx==0.4.9' 'numpy==2.2.6' 'Pillow==12.2.0'
for item in kokoro-v1.0.onnx voices-v1.0.bin; do
  curl -fsSL --retry 4 --max-time 240 "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/$item" -o "$item"
done
sha256sum -c <<'HASHES'
beb0d1848dee9a49da392cc3df26958d46cfa35d321edf434f52949153f0df3a  kokoro-v1.0.onnx
bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d  voices-v1.0.bin
HASHES
