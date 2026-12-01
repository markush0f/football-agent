#!/usr/bin/env bash

# Mantén el servidor en esta terminal para poder pararlo con Ctrl+C.
exec llama serve -hf bartowski/Qwen2.5-3B-Instruct-GGUF:Q4_K_M \
    --host 127.0.0.1 --port 9931 -c 8192 --no-mmproj "$@"
