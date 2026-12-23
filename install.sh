#!/usr/bin/env bash
# Install the memory-governance skill for Muse.
# Usage: ./install.sh [target-dir]   (default: ~/workspace/custom-skills/memory_governance)
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"
DST="${1:-$HOME/workspace/custom-skills/memory_governance}"
mkdir -p "$DST"
cp "$SRC/SKILL.md" "$SRC/skill.yaml" "$DST/"
cp -r "$SRC/templates" "$SRC/scripts" "$SRC/examples" "$DST/"
echo "Installed to $DST"
