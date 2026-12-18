#!/bin/bash
# 30 cold runs of each mode, interleaved, each in a fresh process; then 15
# AOT builds and 15 plain builds. Raw lines go to results/raw.jsonl.
cd "$(dirname "$0")/.."
export NODE_ENV=production
mkdir -p results; : > results/raw.jsonl
for i in $(seq 1 30); do
    echo "{\"mode\":\"default\",\"r\":$(bun src/run.ts)}" >> results/raw.jsonl
    echo "{\"mode\":\"precompile\",\"r\":$(PRECOMPILE=1 bun src/run.ts)}" >> results/raw.jsonl
    echo "{\"mode\":\"aot\",\"r\":$(ENTRY=../dist/app.js bun src/run.ts)}" >> results/raw.jsonl
done
for i in $(seq 1 15); do
    echo "{\"mode\":\"aot-build\",\"r\":$(bun src/build.ts)}" >> results/raw.jsonl
    echo "{\"mode\":\"plain-build\",\"r\":$(bun src/plain.ts)}" >> results/raw.jsonl
done
