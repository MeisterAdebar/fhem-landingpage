#!/bin/sh
# Holt die anonyme FHEM-Nutzungsstatistik (fheminfo) von fhem.de und schreibt
# eine kompakte Momentaufnahme nach data/statistics.json. Die Seite rendert sie
# beim Build ein (Ueberblick, Betriebssysteme, Update-Alter, Top-Module, Herkunft).
# Der Endpunkt hat kein CORS, ein Live-Abruf im Browser scheitert, daher Snapshot.
# Aufruf aus beliebigem Verzeichnis: tools/update-statistics.sh
set -eu
URL="https://fhem.de/stats/statistics2.cgi?type=json"
DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)

curl -fsS -4 --max-time 60 "$URL" | python3 -c '
import json, sys
src = json.load(sys.stdin)
d = src["data"]
osmap = {"linux":"Linux","MSWin32":"Windows","darwin":"macOS","cygwin":"Cygwin","freebsd":"FreeBSD"}
os_ = sorted(((osmap.get(k, k), int(v)) for k, v in d["system"]["os"].items()),
             key=lambda x: x[1], reverse=True)
age = {k: int(v) for k, v in d["system"]["age"].items()}
mods = sorted(d["modules"].items(), key=lambda kv: kv[1].get("installations", 0), reverse=True)[:15]
mods = [[n, v["installations"], v["definitions"]] for n, v in mods]
perl = sorted(d["system"]["perl"].items(), key=lambda kv: int(kv[1]), reverse=True)[:6]
perl = [[k, int(v)] for k, v in perl]
# Volle Modulliste (wie im Original nur Module mit mehr als einer Installation),
# fuer die durchsuch- und sortierbare Tabelle auf der Statistikseite.
mods_all = sorted(((n, v["installations"], v["definitions"])
                   for n, v in d["modules"].items() if v.get("installations", 0) > 1),
                  key=lambda x: x[1], reverse=True)
mods_all = [[n, i, df] for n, i, df in mods_all]
geo = sorted(d["geo"]["countrycode"].items(), key=lambda kv: kv[1].get("count", 0), reverse=True)[:8]
geo = [[v["name"], v["count"]] for _, v in geo]
out = {
    "updated": src["updated"], "started": src["started"],
    "nodesToday": int(src["nodesToday"]), "nodes12": int(src["nodes12"]),
    "nodesTotal": int(src["nodesTotal"]),
    "os": os_, "age": age, "perl": perl, "modules": mods, "countries": geo,
}
json.dump(out, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(sys.argv[1], "a").write("\n")
import os as _os
mpath = _os.path.join(_os.path.dirname(sys.argv[1]), "modules.json")
json.dump(mods_all, open(mpath, "w", encoding="utf-8"), ensure_ascii=False)
open(mpath, "a").write("\n")
print("update-statistics: data/statistics.json + data/modules.json geschrieben "
      "(nodesTotal=%d, Module>1=%d)" % (out["nodesTotal"], len(mods_all)))
' "$DIR/data/statistics.json"
