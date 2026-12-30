#!/bin/sh
# Counts the FHEM modules (files NN_*.pm in trunk/fhem/FHEM) in the SVN and writes
# the number to data/stats.json, the only place the pages take it from.
# Run from any directory: tools/update-stats.sh
set -eu
URL="https://svn.fhem.de/fhem/trunk/fhem/FHEM/"
DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)

count=$(curl -fsS -4 --max-time 60 "$URL" \
  | grep -oE 'href="[0-9][0-9]_[^"/]*\.pm"' \
  | sort -u | wc -l | tr -d ' ')

if [ "${count:-0}" -lt 100 ]; then
  echo "update-stats: implausible module count ($count), aborting" >&2
  exit 1
fi

mkdir -p "$DIR/data"
printf '{\n  "modules": %s,\n  "source": "svn.fhem.de/fhem/trunk/fhem/FHEM (NN_*.pm)",\n  "updated": "%s"\n}\n' \
  "$count" "$(date +%Y-%m-%d)" > "$DIR/data/stats.json"
echo "update-stats: data/stats.json written (modules=$count)"
