#!/usr/bin/env bash

model="$HOME/.lmstudio/models/lmstudio-community/Qwen3.6-35B-A3B-GGUF/Qwen3.6-35B-A3B-Q4_K_M.gguf"
if [[ ! -r "$model" ]]; then
    printf 'No se puede leer el modelo: %s\n' "$model" >&2
    exit 1
fi

# Mantén el servidor en esta terminal para poder pararlo con Ctrl+C.
exec llama serve -m "$model" --alias Qwen3.6-35B-A3B \
    --host 127.0.0.1 --port 9931 -c 8192 -np 1 --no-mmproj \
    --device CUDA0 -ngl all --cpu-moe --reasoning off --no-warmup "$@"
