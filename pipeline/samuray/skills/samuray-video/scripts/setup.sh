#!/bin/bash
# Installs the engine's dependencies into WORK (default ~/samuray). Safe to run again.
set -e
WORK="${1:-$HOME/samuray}"; HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$WORK/models" "$WORK/projects"; cp -r "$HERE/engine" "$HERE"/*.py "$HERE"/*.mjs "$WORK/"
cd "$WORK"; [ -f package.json ] || echo '{"private":true}' > package.json
[ -d node_modules/three ] && [ -d node_modules/@fontsource/dela-gothic-one ] || npm i three@0.170 @fontsource/dela-gothic-one >/dev/null
B=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
for f in kokoro-v1.0.onnx voices-v1.0.bin; do [ -s models/$f ] || { curl -fsSL -o models/$f.part $B/$f && mv models/$f.part models/$f; }; done
python3 -c "import kokoro_onnx, soundfile, numpy" 2>/dev/null || pip install -q --break-system-packages kokoro-onnx soundfile numpy
G="$(npm root -g)"
node -e "require('$G/playwright')" 2>/dev/null || [ -d node_modules/playwright ] || { npm i playwright && npx playwright install chromium; }
command -v ffmpeg >/dev/null || { echo "ffmpeg missing"; exit 1; }
echo "ready: $WORK"
