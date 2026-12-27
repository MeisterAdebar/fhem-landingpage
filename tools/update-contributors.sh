#!/bin/sh
# Reads MAINTAINER.txt from fhem.de and writes data/contributors.json for the
# contributors page: {"updated": "DD.MM.YYYY", "files": [[file, [maintainers],
# orphan, forum area, forum link], ...]}. Maintainers appear with the nickname
# from that file, spellings that differ only in case, "-", "." or "ö"/"oe" are merged.
# Run from any directory, by hand when needed: tools/update-contributors.sh
set -eu
DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)

python3 - "$DIR" <<'PY'
import collections, json, os, re, sys, urllib.request
from email.utils import parsedate_to_datetime

root = sys.argv[1]
with urllib.request.urlopen("https://fhem.de/MAINTAINER.txt", timeout=60) as r:
    text = r.read().decode("utf-8-sig")
    changed = parsedate_to_datetime(r.headers["Last-Modified"])

def key(name):
    return re.sub(r"[-.]", "", name.lower()).replace("ö", "oe")


rows, seen = [], collections.defaultdict(collections.Counter)
body = re.split(r"^=+$", text, maxsplit=1, flags=re.M)[1]
for line in re.split(r"^Files that every", body, maxsplit=1, flags=re.M)[0].splitlines():
    if not line.strip():
        continue
    parts = line.split(None, 2)
    if len(parts) < 3:
        sys.exit("update-contributors: Zeile nicht lesbar: %r" % line)
    path, who, forum = parts
    names = [n for n in re.split(r"[/,]", who) if n]
    orphan = any(n.lower() == "orphan" for n in names)
    names = [n for n in names if n.lower() != "orphan"]
    for n in names:
        seen[key(n)][n] += 1
    m = re.search(r"https?://forum\.fhem\.de/\S+", forum)
    link = m.group(0).replace("http://", "https://", 1) if m else ""
    forum = " ".join(re.sub(r"https?://\S+", "", forum).split())
    rows.append([path, names, orphan, forum, link])

best = {k: max(c, key=lambda n: (c[n], n != n.lower(), n)) for k, c in seen.items()}
for row in rows:
    row[1] = list(dict.fromkeys(best[key(n)] for n in row[1]))

if len(rows) < 400 or len(best) < 80:
    sys.exit("update-contributors: unplausibel (%d Dateien, %d Namen), breche ab" % (len(rows), len(best)))
with open(os.path.join(root, "data", "contributors.json"), "w", encoding="utf-8") as f:
    f.write('{"updated": "%s", "files": [\n' % changed.strftime("%d.%m.%Y"))
    f.write(",\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n]}\n")
print("update-contributors: data/contributors.json geschrieben (%d Dateien, %d Namen)" % (len(rows), len(best)))
PY
