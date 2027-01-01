#!/bin/sh
# Fetches all figures, rebuilds the site and, if a web root is given, installs it there.
# On the server that hosts the site it is called by nightly.sh, see there.
# Without an argument only data/ and dist/ of the project are refreshed.
#
# Everything happens in a temporary copy. A source that fails or delivers implausible
# figures keeps its old data, a failing build changes nothing at all. Other files in the
# web root are never touched or removed, an existing robots.txt stays as it is.
# Problems go to stderr with exit code 1, so cron sends a mail about them.
# Needs python3, curl and flock. The web root must already contain the site (first
# installation by hand).
set -eu
DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
WEB=${1:-}
FAILED=0

if [ -n "$WEB" ]; then
  if ! grep -qs 'id="spots"' "$WEB/index.html" || [ ! -f "$WEB/download.html" ]; then
    echo "update-all: $WEB does not contain this site yet, giving up" >&2
    exit 1
  fi
  WEB=$(CDPATH= cd -- "$WEB" && pwd)
fi

exec 9<"$0"
flock -n 9 || { echo "update-all: already running, giving up" >&2; exit 1; }

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
trap 'exit 1' HUP INT TERM
mkdir "$TMP/site"
(cd "$DIR" && tar cf - --exclude=./dist --exclude=./.git .) | (cd "$TMP/site" && tar xf -)
cp -R "$TMP/site/data" "$TMP/good"

# check: the new figures must be complete and must not have dropped by more than a third.
check() {
  python3 - "$TMP/good" "$TMP/site/data" <<'PY'
import json, os, sys


def sizes(folder):
    def load(name):
        with open(os.path.join(folder, name), encoding="utf-8") as f:
            return json.load(f)
    s = load("statistics.json")
    return {
        "installations": s["nodesTotal"], "installations (12 months)": s["nodes12"],
        "operating systems": sum(n for _, n in s["os"]), "countries": len(s["countries"]),
        "module table": len(load("modules.json")), "model table": len(load("models.json")),
        "modules in SVN": load("stats.json")["modules"],
        "maintained files": len(load("contributors.json")["files"]),
        "descriptions": len(load("summaries.json")),
        "version": len(load("release.json")["version"]),
    }


old, new = sizes(sys.argv[1]), sizes(sys.argv[2])
bad = ["%s %s -> %s" % (k, old[k], new[k]) for k in old if new[k] < old[k] * 2 / 3]
if bad:
    sys.exit("implausible: " + ", ".join(bad))
PY
}

# step NAME SCRIPT...: run the scripts as one unit, on any problem restore the old data.
step() {
  name=$1
  shift
  ok=1
  for script in "$@"; do
    timeout 600 sh "$TMP/site/tools/$script" || { ok=0; break; }
  done
  if [ $ok = 1 ] && check; then
    rm -rf "$TMP/good"
    cp -R "$TMP/site/data" "$TMP/good"
  else
    echo "update-all: $name failed, keeping the old data" >&2
    rm -rf "$TMP/site/data"
    cp -R "$TMP/good" "$TMP/site/data"
    FAILED=1
  fi
}

step "statistics" update-statistics.sh
step "module count" update-stats.sh
step "contributors" update-contributors.sh

# The descriptions come from the release archive (about 40 MB), so it is only fetched
# for a new version. Both belong together: without descriptions no new version either.
cp "$DIR/data/release.json" "$TMP/release.old"
step "release" update-release.sh
if ! cmp -s "$TMP/release.old" "$TMP/site/data/release.json"; then
  cp "$TMP/site/data/release.json" "$TMP/release.new"
  cp "$TMP/release.old" "$TMP/good/release.json"
  cp "$TMP/release.new" "$TMP/site/data/release.json"
  step "descriptions of the new release" update-summaries.sh
fi

python3 "$TMP/site/tools/build.py" || { echo "update-all: build failed, nothing changed" >&2; exit 1; }

# All pages complete? Every German page needs its English counterpart.
for page in index statistics download applications contributors imprint 404; do
  for file in "$page.html" "en/$page.html"; do
    if ! tail -c 200 "$TMP/site/dist/$file" | grep -q '</html>' || [ "$(wc -c <"$TMP/site/dist/$file")" -lt 20000 ]; then
      echo "update-all: $file is incomplete, nothing changed" >&2
      exit 1
    fi
  done
done

# put FROM TO: copy changed files one by one, each replaced in a single step. Pages last,
# so they never refer to data that is not there yet.
put() {
  (cd "$1" && find . -type f ! -name '*.html' && find . -type f -name '*.html') | while IFS= read -r file; do
    file=${file#./}
    if [ "$file" = robots.txt ] && [ -f "$2/$file" ]; then continue; fi
    if cmp -s "$1/$file" "$2/$file"; then continue; fi
    mkdir -p "$2/$(dirname "$file")"
    cp "$1/$file" "$2/$file.new"
    chmod 644 "$2/$file.new"
    mv "$2/$file.new" "$2/$file"
    echo "update-all: $2/$file"
  done
}

put "$TMP/site/data" "$DIR/data"
put "$TMP/site/dist" "$DIR/dist"
if [ -n "$WEB" ]; then put "$TMP/site/dist" "$WEB"; fi

[ $FAILED = 0 ] || exit 1
echo "update-all: done"
