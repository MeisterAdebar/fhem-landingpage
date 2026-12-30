#!/bin/sh
# Fetches the anonymous FHEM usage statistics (fheminfo) from fhem.de and writes a
# compact snapshot to data/statistics.json. The build renders it into the page
# (overview, operating systems, update age, top modules, origin). The endpoint sends
# no CORS headers, so a live request from the browser would fail, hence the snapshot.
# Run from any directory: tools/update-statistics.sh
set -eu
URL="https://fhem.de/stats/statistics2.cgi?type=json"
DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)

curl -fsS -4 --max-time 60 "$URL" | python3 -c '
import json, re, sys
src = json.load(sys.stdin)
d = src["data"]
osmap = {"linux":"Linux","MSWin32":"Windows","darwin":"macOS","cygwin":"Cygwin","freebsd":"FreeBSD"}
os_ = sorted(((osmap.get(k, k), int(v)) for k, v in d["system"]["os"].items()),
             key=lambda x: x[1], reverse=True)
age = {k: int(v) for k, v in d["system"]["age"].items()}
perl = sorted(d["system"]["perl"].items(), key=lambda kv: int(kv[1]), reverse=True)
perl = [[k, int(v)] for k, v in perl]
# Full module list (like the original only modules with more than one installation)
# for the table on the statistics page that can be searched and sorted.
# Model names are free text sent by the installations. Drop values that look like
# keys (long base64) or vehicle identification numbers, they must not be republished.
private = re.compile(r"[A-Za-z0-9+/ ]{40,}=+|[A-Za-z0-9+/]{40,}|(?=.*[0-9])[A-HJ-NPR-Z0-9]{17}")
models = {}
dropped = 0
for mod, entries in d["models"].items():
    if d["modules"].get(mod, {}).get("installations", 0) < 2:
        continue
    rows = {}
    for name, v in entries.items():
        name = " ".join(re.sub(r"[^\x20-\x7e\u00a1-\uffff]", " ", name).split())
        if private.fullmatch(name):
            dropped += 1
            continue
        row = rows.setdefault(name, [name, 0, 0])
        row[1] += v["installations"]
        row[2] += v["definitions"]
    if rows:
        models[mod] = sorted(rows.values(), key=lambda r: (-r[1], r[0].lower()))
mods_all = sorted(((n, v["installations"], v["definitions"])
                   for n, v in d["modules"].items() if v.get("installations", 0) > 1),
                  key=lambda x: x[1], reverse=True)
mods_all = [[n, i, df, len(models.get(n, []))] for n, i, df in mods_all]
geo = sorted(d["geo"]["countrycode"].items(), key=lambda kv: kv[1].get("count", 0), reverse=True)
geo = [[code, v["name"], v["count"]] for code, v in geo]
regions = sorted(((n, int(c)) for n, c in d["geo"]["regionname"].get("DE", {}).items()),
                 key=lambda x: x[1], reverse=True)
out = {
    "updated": src["updated"], "started": src["started"],
    "nodesToday": int(src["nodesToday"]), "nodes12": int(src["nodes12"]),
    "nodesTotal": int(src["nodesTotal"]),
    "os": os_, "age": age, "perl": perl, "modules": mods_all[:15], "countries": geo, "regions": regions,
}
json.dump(out, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(sys.argv[1], "a").write("\n")
import os as _os
mpath = _os.path.join(_os.path.dirname(sys.argv[1]), "modules.json")
json.dump(mods_all, open(mpath, "w", encoding="utf-8"), ensure_ascii=False)
open(mpath, "a").write("\n")
with open(_os.path.join(_os.path.dirname(sys.argv[1]), "models.json"), "w", encoding="utf-8") as f:
    json.dump(models, f, ensure_ascii=False, separators=(",", ":"))
    f.write("\n")
print("update-statistics: data/statistics.json + data/modules.json + data/models.json written "
      "(nodesTotal=%d, modules>1=%d, private model values dropped=%d)" % (out["nodesTotal"], len(mods_all), dropped))
' "$DIR/data/statistics.json"
