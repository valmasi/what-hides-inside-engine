#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
case "$1" in
three-remotion)
  npm ci --no-audit --no-fund
  ;;
godot)
  sudo apt-get update -qq
  sudo apt-get install -y -qq xvfb xauth libgl1-mesa-dri libglx-mesa0 > /dev/null
  dir="$(mktemp -d)"
  zip=Godot_v4.5.1-stable_linux.x86_64.zip
  curl -fsSL --retry 2 --max-time 180 "https://github.com/godotengine/godot-builds/releases/download/4.5.1-stable/$zip" -o "$dir/$zip"
  echo "02ec53d1cc7dbb9cc6355393c61b9ab43d1244751a124f10248a4802830788cd  $dir/$zip" | sha256sum -c -
  unzip -q "$dir/$zip" -d "$dir"
  mkdir -p "$HOME/.local/bin"
  install -m 755 "$dir/${zip%.zip}" "$HOME/.local/bin/godot4"
  ;;
*) echo "Unsupported engine" >&2; exit 1;;
esac
