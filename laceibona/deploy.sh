#!/usr/bin/env bash
# Usage: laceibona/deploy.sh [branch]   (default "test" -> preview URL only; use "main" for production)
# Builds the art, assembles the site in laceibona/dist/ (the page and fonts from
# html/, plus laceibona/site/), and uploads it to Cloudflare Pages with the
# wrangler already installed for the weather station, under the same login.
# First time only:
#   ../LaCeibona_weatherstation/fetcher/node_modules/.bin/wrangler pages project create laceibona-aves --production-branch main
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(dirname "$HERE")"
BRANCH="${1:-test}"
WRANGLER="$(dirname "$ROOT")/LaCeibona_weatherstation/fetcher/node_modules/.bin/wrangler"
python3 "$HERE/tools/build_art.py"
DIST="$HERE/dist"
rm -rf "$DIST"
mkdir -p "$DIST"
cp -r "$ROOT/html/index.html" "$ROOT/html/fonts" "$DIST/"
cp -r "$HERE/site/." "$DIST/"
cd "$ROOT"
"$WRANGLER" pages deploy "$DIST" --project-name laceibona-aves --branch "$BRANCH" --commit-dirty=true
