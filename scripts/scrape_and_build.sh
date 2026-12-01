#!/usr/bin/env bash
# Simple wrapper for the whole pipeline
# Usage: ./scripts/scrape_and_build.sh <url> <output_file>
set -euo pipefail

URL="$1"
OUTPUT="$2"

if [[ -z "$URL" || -z "$OUTPUT" ]]; then
  echo "Usage: $0 <url> <output_file>"
  exit 1
fi

mkdir -p data

# Export PYTHONPATH for local run (inside Docker this is already set)
export PYTHONPATH="$(pwd)/src"

# Step 1: fetch page and save as Markdown
python -m scraper.crawler "$URL" > data/page.md

# Step 2: derive title from the markdown and rename the file
# Get first heading line (# ...)
raw_title=$(sed -n '1p' data/page.md | sed 's/^# *//')
if [[ -z "$raw_title" ]]; then
  # Fallback if no heading
  raw_title="page"
fi
# Slugify: lowercase, replace non-alnum with underscore
slug=$(echo "$raw_title" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9]/_/g')

mv data/page.md "data/${slug}.md"

# Step 3: generate the e‑book from the renamed markdown
# python -m ebook.generator "data/${slug}.md" "$OUTPUT"

# echo "Done: $OUTPUT"
echo "Markdown generated at: data/${slug}.md"
