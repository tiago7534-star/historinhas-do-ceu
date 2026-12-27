# prepara tudo: bash setup.sh  (~3-5 min)
set -e; cd "$(dirname "$0")"
pip install --break-system-packages -q kokoro-onnx sherpa-onnx soundfile scipy numpy pillow cairocffi 2>&1 | grep -v WARN || true
[ -d node_modules/three ] || npm install --silent three@0.187.0 playwright >/dev/null 2>&1
command -v google-chrome >/dev/null || command -v chromium >/dev/null || npx playwright install --with-deps chromium
if ! fc-list | grep -qi "Poppins"; then mkdir -p ~/.fonts; for w in Bold ExtraBold; do curl -sL -o ~/.fonts/Poppins-$w.ttf https://github.com/google/fonts/raw/main/ofl/poppins/Poppins-$w.ttf; done; fc-cache -f; fi
[ -d ~/mh/makehuman/data ] || GIT_LFS_SKIP_SMUDGE=1 git clone -q --depth 1 https://github.com/makehumancommunity/makehuman ~/mh
mkdir -p ~/kok; for f in kokoro-v1.0.onnx voices-v1.0.bin; do [ -s ~/kok/$f ] || curl -sL -o ~/kok/$f https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f; done
mkdir -p ~/vz; B=https://github.com/k2-fsa/sherpa-onnx/releases/download
[ -s ~/vz/sherpa-onnx-supertonic-3-tts-int8-2026-05-11/voice.bin ] || { rm -rf ~/vz/sherpa-onnx-supertonic-3-tts-int8-2026-05-11; curl -sL $B/tts-models/sherpa-onnx-supertonic-3-tts-int8-2026-05-11.tar.bz2 | tar xj -C ~/vz; }
[ -s ~/vz/sherpa-onnx-whisper-small/small-tokens.txt ] || { rm -rf ~/vz/sherpa-onnx-whisper-small; curl -sL $B/asr-models/sherpa-onnx-whisper-small.tar.bz2 | tar xj -C ~/vz; rm -f ~/vz/sherpa-onnx-whisper-small/small-encoder.onnx ~/vz/sherpa-onnx-whisper-small/small-decoder.onnx; }
[ -f gente_velho_l.json ] || python3 elenco.py | tail -3
bash monta.sh; bash servidor.sh; echo PRONTO; ls gente_*.json | wc -l
