#!/bin/sh
# Collects the short module descriptions ("=item summary" / "summary_DE") from the
# current FHEM release and writes them to data/summaries.json as
# {"module": ["German", "English"]}. The search on the statistics page uses them.
# The archive is only read in memory, nothing is unpacked or executed.
# Run from any directory, by hand when needed: tools/update-summaries.sh
set -eu
DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)

python3 - "$DIR" <<'PY'
import html, io, json, os, re, sys, tarfile, urllib.request

root = sys.argv[1]
rel = json.load(open(os.path.join(root, "data", "release.json"), encoding="utf-8"))
url = "%sfhem-%s.tar.gz" % (rel.get("base") or "https://fhem.de/", rel["version"])
raw = urllib.request.urlopen(url, timeout=120).read()


def clean(text):
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    # Some modules contain UTF-8 text that was encoded twice.
    if "\u00c3" in text:
        try:
            text = text.encode("latin-1").decode("utf-8")
        except UnicodeError:
            pass
    return " ".join(text.split())


out, total = {}, 0
with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as tar:
    for member in tar:
        m = re.search(r"/FHEM/\d\d_([^/]+)\.pm$", member.name)
        if not m or not member.isfile():
            continue
        total += 1
        data = tar.extractfile(member).read()
        try:
            src = data.decode("utf-8")
        except UnicodeDecodeError:
            src = data.decode("latin-1")
        found = {}
        for key, text in re.findall(r"^=item[ \t]+(summary(?:_DE)?)[ \t]+(\S.*)$", src, re.M):
            found.setdefault(key, clean(text))
        de, en = found.get("summary_DE", ""), found.get("summary", "")
        out[m.group(1)] = [de or en, en or de]

described = sum(1 for v in out.values() if v[0])
if total < 100 or described < total / 2:
    sys.exit("update-summaries: unplausibel (%d Module, %d Beschreibungen), breche ab" % (total, described))
with open(os.path.join(root, "data", "summaries.json"), "w", encoding="utf-8") as f:
    json.dump(dict(sorted(out.items(), key=lambda x: x[0].casefold())), f, ensure_ascii=False, indent=0)
    f.write("\n")
print("update-summaries: data/summaries.json geschrieben (%d Module, %d mit Beschreibung)" % (total, described))
PY
