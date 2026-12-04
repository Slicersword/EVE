#!/usr/bin/env bash
# M13 - build local speech recognition and verify the multilingual tiny model.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p third_party models
source_dir=third_party/whisper.cpp
version=v1.9.6
revision=96ec4d9823e9d0211944172da35f9f29134af990
upstream=https://github.com/ggml-org/whisper.cpp.git
if [ ! -e "$source_dir" ]; then
  git clone --depth 1 --branch "$version" "$upstream" "$source_dir"
elif [ ! -d "$source_dir/.git" ]; then
  echo "Preserve your existing $source_dir in another folder, then rerun M13."
  exit 1
elif [ "$(git -C "$source_dir" rev-parse HEAD)" != "$revision" ]; then
  if [ "$(git -C "$source_dir" describe --tags --exact-match HEAD 2>/dev/null || true)" != v1.7.4 ] ||
     [ -n "$(git -C "$source_dir" status --porcelain --untracked-files=no)" ]; then
    echo "Preserve your customized $source_dir in another folder, then rerun M13."
    exit 1
  fi
  git -C "$source_dir" fetch --depth 1 "$upstream" "refs/tags/$version"
  [ "$(git -C "$source_dir" rev-parse 'FETCH_HEAD^{commit}')" = "$revision" ]
  git -C "$source_dir" switch --detach "$revision"
fi
[ "$(git -C "$source_dir" rev-parse HEAD)" = "$revision" ]
# Compile for the Pi 4 instruction set even on a newer ARM64 build host.
cmake -S "$source_dir" -B "$source_dir/build" -DCMAKE_BUILD_TYPE=Release -DWHISPER_BUILD_TESTS=OFF \
  -DGGML_NATIVE=OFF -DGGML_CPU_ARM_ARCH=armv8-a
cmake --build "$source_dir/build" --parallel 2 --target whisper-cli
model=models/ggml-tiny.bin
digest=be07e048e1e599ad46341c8d2a135645097a538221678b7acdd1b1919c6e1b21
if ! echo "$digest  $model" | sha256sum --check --status; then
  download=$(mktemp models/ggml-tiny.XXXXXXXX)
  trap 'rm -f "$download"' EXIT
  curl -fL --retry 3 -o "$download" https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-tiny.bin
  echo "$digest  $download" | sha256sum -c -
  mv "$download" "$model"
fi
"$source_dir/build/bin/whisper-cli" --help >/dev/null 2>&1
echo "Voice parts installed. Next:  ./eve stage M13"
