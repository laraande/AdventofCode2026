#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

day=$((10#${1:?usage: fetch.sh DAY}))
out=$(printf "inputs/day%02d.txt" "$day")

if [[ -s $out ]]; then echo "$out already exists"; exit 0; fi
[[ -f .env ]] || { echo "missing .env: cp .env.example .env and add your session cookie"; exit 1; }
source .env

mkdir -p inputs
curl -sSf --cookie "session=$AOC_SESSION" \
  -A "github.com/laraande/AdventofCode2026" \
  "https://adventofcode.com/2026/day/$day/input" -o "$out"
echo "saved $out"
