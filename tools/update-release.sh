#!/bin/sh
# Finds the latest FHEM release and writes data/release.json (version, date, base).
# The version comes from the SVN tags, not from the start page of fhem.de, because
# that page is the one this project may replace. A tag only counts once all three
# packages can be downloaded. The date is the one of the tar.gz on the server.
# Run from any directory: tools/update-release.sh
set -eu
DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)

python3 - "$DIR" <<'PY'
import json, os, re, sys, urllib.error, urllib.request
from email.utils import parsedate_to_datetime

BASE = "https://fhem.de/"
path = os.path.join(sys.argv[1], "data", "release.json")


def number(version):
    return tuple(int(n) for n in version.split("."))


with open(path, encoding="utf-8") as f:
    old = json.load(f)
with urllib.request.urlopen("https://svn.fhem.de/fhem/tags/", timeout=60) as r:
    page = r.read().decode("utf-8", "replace")
tags = {"%s.%s" % t for t in re.findall(r'href="FHEM_(\d+)[._](\d+)/"', page)}
if old["version"] not in tags:
    sys.exit("update-release: tag of the current version %s not found, giving up" % old["version"])


def released(version):
    """Date of the tar.gz, or None as long as one of the packages is missing."""
    day = None
    for ext in ("deb", "zip", "tar.gz"):
        req = urllib.request.Request("%sfhem-%s.%s" % (BASE, version, ext), method="HEAD")
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                day = parsedate_to_datetime(r.headers["Last-Modified"])
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            raise
    return day.strftime("%d.%m.%Y")


new = dict(old)
for version in sorted((t for t in tags if number(t) > number(old["version"])), key=number, reverse=True):
    day = released(version)
    if day:
        new = {"version": version, "date": day, "base": BASE}
        break
if new != old:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(new, f, ensure_ascii=False, indent=2)
        f.write("\n")
print("update-release: version %s (%s)%s" % (new["version"], new["date"], "" if new == old else ", was " + old["version"]))
PY
