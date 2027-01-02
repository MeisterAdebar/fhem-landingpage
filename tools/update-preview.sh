#!/bin/sh
# Takes a new screenshot of the start page for preview.png (1200 x 630), the picture
# that messengers and social networks show when somebody shares the link.
# Run it by hand when build.py reports that the picture is outdated, then look at it.
# Needs Chrome or Chromium, so it belongs on the computer of whoever edits the site and
# is not part of update-all.sh.
set -eu
DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)

for name in google-chrome google-chrome-stable chromium chromium-browser; do
  if command -v "$name" >/dev/null; then BROWSER=$name; break; fi
done
[ -n "${BROWSER:-}" ] || { echo "update-preview: Chrome or Chromium not found" >&2; exit 1; }

python3 "$DIR/tools/build.py" >/dev/null
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
trap 'exit 1' HUP INT TERM

python3 - "$DIR" "$TMP" "$BROWSER" <<'PY'
import functools, http.server, os, re, shutil, struct, subprocess, sys, threading

root, tmp, browser = sys.argv[1:]
site = os.path.join(tmp, "site")
shutil.copytree(os.path.join(root, "dist"), site)
path = os.path.join(site, "index.html")
with open(path, encoding="utf-8") as f:
    page = f.read()

# As with a mouse: no outlines around the clickable objects. Without the click hint.
# The column of the picture is wider, so that the whole room fits into the taller hero.
page = page.replace("(hover:none),(pointer:coarse)", "(min-width:99999px)")
page = page.replace("navigator.sendBeacon", "void ")
page = page.replace("</head>", "<style>.badge{display:none!important}.hero.hero.hero{grid-template-columns:39% 61%}</style></head>")
# Stretch the hero so that the strip below it ends exactly at the lower edge. The height
# is fixed, because innerHeight is smaller than the screenshot while the page loads.
page = page.replace("</body>", """<script>addEventListener("load",()=>{
const hero=document.querySelector(".hero"),band=document.querySelector(".band");
hero.style.minHeight=hero.offsetHeight+630-band.getBoundingClientRect().bottom+"px"})</script></body>""")
with open(path, "w", encoding="utf-8") as f:
    f.write(page)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=site))
threading.Thread(target=server.serve_forever, daemon=True).start()
shot = os.path.join(tmp, "shot.png")
subprocess.run([browser, "--headless=new", "--user-data-dir=" + os.path.join(tmp, "profile"),
                "--hide-scrollbars", "--force-device-scale-factor=1",
                "--blink-settings=preferredColorScheme=1", "--window-size=1200,630",
                "--virtual-time-budget=5000", "--screenshot=" + shot,
                "http://127.0.0.1:%d/" % server.server_port],
               stderr=subprocess.DEVNULL, timeout=60, check=True)
with open(shot, "rb") as f:
    size = struct.unpack(">II", f.read(24)[16:])
if size != (1200, 630) or os.path.getsize(shot) < 100000:
    sys.exit("update-preview: screenshot looks wrong (%d x %d), keeping the old picture" % size)
shutil.copyfile(shot, os.path.join(root, "preview.png"))
PY

python3 "$DIR/tools/build.py" --stamp-preview >/dev/null
echo "update-preview: preview.png renewed, please have a look at it"
