#!/usr/bin/env python3
# Baut aus der Vorlage index.html plus den Sprach- und Datendateien fertig
# gerenderte, crawlbare Seiten: die Startseite (/ deutsch, /en/ englisch) und
# die Statistikseite (/statistik.html, /en/statistik.html). Beide teilen sich
# denselben Shell (Kopf, Navbar, Fuss, Styles, Script) aus index.html; nur der
# <main>-Inhalt unterscheidet sich (Statistik aus pages/statistik.html). Der
# Inhalt wird eingebacken (kein leerer Body fuer JS-lose Crawler/Scraper),
# JavaScript ergaenzt nur: Menue schliessen (alle Seiten), Kopierknoepfe
# (Download), Modultabelle (Statistik). Dazu robots.txt und sitemap.xml.
#
# Quelle bleibt eine: Texte in lang/de.json + lang/en.json, Systemliste in
# data/systems.json, Version in data/release.json, Modulzahl in data/stats.json,
# Statistik-Momentaufnahme in data/statistics.json (tools/update-statistics.sh).
#
# Ebenso gebaut werden Download (pages/download.html) und Impressum
# (pages/impressum.html, im Entwurf bewusst noindex und nicht in der Sitemap).
#
# The applications page lists the metadata of apps/*.fhem (AppInstaller format).
# The files themselves are not published; the catalogue belongs on fhem.de.
#
# Aufruf aus beliebigem Verzeichnis:  python3 tools/build.py
#
# HOST ist die Zieladresse. Bei einer echten Uebernahme nur diese eine Zeile auf
# die finale Domain aendern, dann neu bauen.
import math
import glob
import html as _html
import json
import hashlib
import os
import re
import shutil
import sys
from datetime import date

HOST = "https://fhem-design.tailcab18f.ts.net"


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
CATS = ["standard", "brand", "kind", "service"]
ASSETS = ["raum.svg", "vorschau.png"]
DATADIRS = ["lang", "data", "img"]


def load(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return json.load(f)


# Up to this number the applications page shows a plain list without search.
APPS_FLAT = 12


def load_apps():
    """Read the top-level metadata from the header of each apps/*.fhem file.

    Only plain "key: value" pairs and "key: |" blocks are needed here, so this
    works without a YAML library. The dialog definitions are skipped.
    """
    def items(head, key):
        """Names in a list: [a, b], a block list or a mapping name: version."""
        m = re.search(r"^([ \t]*)%s:[ \t]*(.*)\n((?:\1[ \t]+.*\n)*)" % key, head, re.M)
        if not m:
            return []
        raw = m.group(2).strip().strip("[]").split(",") if m.group(2).strip() else m.group(3).splitlines()
        names = [re.sub(r"^-\s+|:\s.*$|:$", "", x.strip()).strip("\"'") for x in raw]
        return [n for n in names if n]

    apps = []
    for p in sorted(glob.glob(os.path.join(ROOT, "apps", "*.fhem"))):
        name = os.path.basename(p)
        with open(p, encoding="utf-8-sig") as f:
            m = re.match(r"#% BEGIN[ \t]*\n(.*?)^#% END[ \t]*$", f.read(), re.S | re.M)
        if not m:
            raise SystemExit("build: Kopf fehlt in apps/%s" % name)
        head = re.sub(r"^#%? ?", "", m.group(1), flags=re.M)
        app = {}
        for key, val, block in re.findall(r"^(\w+):[ \t]*(.*)\n((?:[ \t]+.*\n)*)", head, re.M):
            app[key] = " ".join(block.split()) if val.strip() in ("|", "|-", ">", ">-") else val.strip().strip("\"'")
        app["tags"] = ", ".join(items(head, "tags"))
        app["modules"] = items(head, "modules")
        for key in ("title", "summary", "description"):
            if not app.get(key):
                raise SystemExit("build: %s fehlt in apps/%s" % (key, name))
        apps.append(app)
    return apps


def esc(s):
    return _html.escape(str(s), quote=False)


def mod_floor(modules):
    """Round down to full tens so that "more than N modules" stays true."""
    return (modules - 1) // 10 * 10 if modules else 400


def with_stats(s, modules):
    return str(s).replace("{modules}", str(mod_floor(modules)))


def fmt_date(d, lang):
    """data/release.json holds DD.MM.YYYY; the English pages use "Oct 24, 2026"."""
    if lang == "de" or not re.fullmatch(r"\d\d\.\d\d\.\d{4}", d):
        return d
    day, month, year = d.split(".")
    names = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    return "%s %d, %s" % (names[int(month) - 1], int(day), year)


def render(lang, pre, inner, post, de, en, systems, release, stats, statistics, cfg):
    """Setzt eine vollstaendige Seite aus Shell (pre+post) und <main>-Inhalt
    (inner) zusammen und wendet alle Transformationen an. cfg steuert die
    seitenabhaengigen Teile (Titel, Pfad, Navigation)."""
    T = dict(de)
    if lang == "en":
        T.update(en)
    modules = (stats or {}).get("modules")
    h = pre + inner + post
    # Version in the address, so that browsers fetch a changed picture right away.
    with open(os.path.join(ROOT, "raum.svg"), "rb") as f:
        h = h.replace("url(/raum.svg)", "url(/raum.svg?v=%s)" % hashlib.sha256(f.read()).hexdigest()[:8])

    # 1) Alle data-i18n-Elemente fuellen (sie sind in der Vorlage leer).
    # The key may be followed by further attributes (target, rel, ...).
    h = re.sub(
        r'(<[^<>]*\bdata-i18n="([^"]+)"[^<>]*>)',
        lambda m: m.group(1) + (with_stats(T[m.group(2)], modules) if m.group(2) in T else ""),
        h)

    # 1b) {t:key} inserts a text into attributes and scripts of the fragments.
    h = re.sub(r"\{t:(\w+)\}", lambda m: _html.escape(T[m.group(1)], quote=True), h)

    # 2) + 3) Systemliste nach Kategorie gruppiert vorrendern.
    # "name_en" is optional (generic terms only), "first" pins an entry to the
    # front of its group; everything else is sorted by the displayed name.
    def sysname(o):
        return o.get("name_en", o["name"]) if lang == "en" else o["name"]

    ordered = sorted(systems, key=lambda o: (not o.get("first"), sysname(o).casefold()))

    def syschip(o):
        title = _html.escape(T.get("sys_" + o["name"], ""), quote=True)
        if o.get("wiki"):
            return '<a class="syschip" href="%s" target="_blank" rel="noopener" title="%s">%s</a>' % (
                esc(o["wiki"]), title, esc(sysname(o)))
        return '<span class="syschip" title="%s">%s</span>' % (title, esc(sysname(o)))
    groups = "".join(
        '<div class="sysgroup"><h3 data-i18n="cat_%s">%s</h3><div class="syschips">%s</div></div>'
        % (c, esc(T.get("cat_" + c, c)), "".join(syschip(o) for o in ordered if o["cat"] == c))
        for c in CATS
    )
    h = h.replace('id="systems">', 'id="systems">' + groups)

    # 3b) Clickable objects in the living room picture (data/room.json, positions
    # in units of raum.svg). Plain <details>, so this works without JavaScript.
    if 'id="spots">' in h:
        byname = {o["name"]: o for o in systems}
        spots = ""
        for s in load("data/room.json"):
            links = [(sysname(byname[n]), byname[n]["wiki"]) for n in s.get("systems", [])] \
                + [(l[2] if lang == "en" and len(l) > 2 else l[0], l[1]) for l in s.get("links", [])]
            name = T["rm_" + s["id"]]
            tilt = "skewY(%sdeg)" % s.get("skew", 0)
            if "quad" in s:
                # left x, its top and bottom y, right x, its top and bottom y: tilt the
                # frame in perspective so all four edges run along the object
                xl, tl, bl, xr, tr, br = s["quad"]
                q = (bl - tl - br + tr) / (bl - tl + br - tr)
                m = (tr + br - tl - bl) / 2 / (xr - xl)
                a = math.radians(10)
                x = (xl + xr) / 2 + (xr - xl) * q / 2
                s.update(x=round(x, 2), y=round((tl + bl) / 2 + m * (x - xl), 2),
                         w=round((xr - xl) * (1 - q * q) / math.cos(a), 2), h=round((bl - tl) * (1 - q), 2))
                tilt = "skewY(%.2fdeg)" % math.degrees(math.atan(m))
                if abs(q) > .001:
                    tilt += " perspective(calc(var(--rw)*%.3f)) rotateY(%ddeg)" % (math.sin(a) / 2 / abs(q), 10 if q > 0 else -10)
            spots += '<details name="room" class="%s" style="--x:%s;--y:%s;--ow:%s;--oh:%s"><summary aria-label="%s"><i style="border-radius:%s;transform:%s"></i></summary><div class="pop"><b>%s</b><p>%s</p><div class="syschips">%s</div></div></details>' % (
                ("up" if s["y"] > 300 else "down") + (" lft" if s["x"] < 200 else " rgt" if s["x"] > 780 else ""), s["x"] / 1000, s["y"] / 680, s["w"] / 1000, s["h"] / 680,
                _html.escape(name, quote=True), s["radius"], tilt,
                esc(name), esc(T["rm_" + s["id"] + "_p"]),
                "".join('<a class="syschip" href="%s" target="_blank" rel="noopener">%s \u2197</a>' % (esc(u), esc(n)) for n, u in links))
        h = h.replace('id="spots">', 'id="spots">' + spots)

    # 4) Download-Block aus release.json (nur falls vorhanden).
    v = release["version"]
    base = release.get("base", "")
    ver = "Version %s%s" % (v, (" \u00b7 " + fmt_date(release["date"], lang)) if release.get("date") else "")
    h = h.replace('id="dlver">', 'id="dlver">' + esc(ver))
    pkg = "".join(
        '<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(base + "fhem-%s.%s" % (v, ext)), esc("fhem-%s.%s" % (v, ext)))
        for ext in ("deb", "tar.gz", "zip")
    )
    h = h.replace('id="dlpkg">', 'id="dlpkg">' + pkg)
    inst = "sudo dpkg -i fhem-%s.deb\nsudo apt-get -f install" % v
    h = h.replace('id="dlinstall">', 'id="dlinstall">' + esc(inst))
    h = h.replace("{version}", v)
    h = h.replace("{relDate}", esc(fmt_date(release.get("date", ""), lang)))
    h = h.replace("{modFloor}", str(mod_floor(modules)))

    # 4b) Statistik-Momentaufnahme aus data/statistics.json (sprachabhaengig
    #     formatierte Zahlen; Balken/Tabellen sprachneutral eingebacken).
    st = statistics or {}

    def fmt(n):
        s = "{:,}".format(int(n))
        return s.replace(",", ".") if lang == "de" else s

    def fmt_pct(x):
        s = "%.1f" % x
        if lang == "de":
            s = s.replace(".", ",")
        return s + "\u00a0%"

    n12 = int(st.get("nodes12", 0)) or 1

    h = h.replace("{statMod}", fmt(modules) if modules is not None else "400+")
    h = h.replace("{statN12}", fmt(st.get("nodes12", 0)))
    h = h.replace("{statToday}", fmt(st.get("nodesToday", 0)))
    h = h.replace("{statTotal}", fmt(st.get("nodesTotal", 0)))
    h = h.replace("{statDate}", esc(st.get("updated", "")))
    h = h.replace("{statSince}", esc(st.get("started", "")))

    age = st.get("age", {})
    agesum = sum(int(x) for x in age.values()) or 1
    for key in ("0", "7", "30", "180", "365", "999"):
        c = int(age.get(key, 0))
        h = h.replace("{age%s}" % key, fmt(c))
        h = h.replace("{age%sp}" % key, str(max(2, round(c * 100 / agesum))))
        h = h.replace("{age%spct}" % key, fmt_pct(c * 100 / agesum))

    def barrows(pairs, denom):
        return "".join(
            '<div class="bar" title="%s: %s (%s)"><span class="barlbl">%s</span>'
            '<span class="bartrack"><i style="width:%s%%"></i></span>'
            '<span class="barnum"><b class="barval">%s</b><span class="barpct">%s</span></span></div>'
            % (esc(name), fmt(c), fmt_pct(int(c) * 100 / denom), esc(name),
               max(2, round(int(c) * 100 / denom)), fmt(c), fmt_pct(int(c) * 100 / denom))
            for name, c in pairs
        )

    # Betriebssysteme als ein 100%-Kompositionsbalken + Legende (Kategorienfarben
    # --c1..--c4, Zweitkodierung ueber die beschriftete Legende).
    os_pairs = st.get("os", [])
    os_total = sum(int(c) for _, c in os_pairs) or 1
    segs, leg = "", ""
    for idx, (name, c) in enumerate(os_pairs):
        p = int(c) * 100 / os_total
        cvar = "--c%d" % min(idx + 1, 4)
        segs += ('<span class="seg" title="%s: %s (%s)" style="width:%s%%;background:var(%s)"></span>'
                 % (esc(name), fmt(c), fmt_pct(p), p, cvar))
        leg += ('<li><span class="chip" style="background:var(%s)"></span>'
                '<span class="legname">%s</span><b class="barval">%s</b>'
                '<span class="barpct">%s</span></li>' % (cvar, esc(name), fmt(c), fmt_pct(p)))
    oscomp = '<div class="compbar" aria-hidden="true">%s</div><ul class="complegend">%s</ul>' % (segs, leg)
    h = h.replace('id="statoscomp">', 'id="statoscomp">' + oscomp)

    # Country and state names: the source is English without umlauts.
    names = cfg.get("countryNames", {}) if lang == "de" else {}
    countries = [(names.get(code, name), c) for code, name, c in st.get("countries", [])]
    states = {"Baden-Wurttemberg": ("Baden-Württemberg", "Baden-Württemberg"),
              "Thuringen": ("Thüringen", "Thuringia"), "Bayern": ("Bayern", "Bavaria"),
              "Hessen": ("Hessen", "Hesse"), "Niedersachsen": ("Niedersachsen", "Lower Saxony"),
              "Nordrhein-Westfalen": ("Nordrhein-Westfalen", "North Rhine-Westphalia"),
              "Rheinland-Pfalz": ("Rheinland-Pfalz", "Rhineland-Palatinate"),
              "Sachsen": ("Sachsen", "Saxony"), "Sachsen-Anhalt": ("Sachsen-Anhalt", "Saxony-Anhalt")}
    regions = [(states.get(n, (n, n))[lang == "en"], c) for n, c in st.get("regions", [])]
    regsum = sum(c for _, c in regions)
    german = next((c for code, _, c in st.get("countries", []) if code == "DE"), 0)
    h = h.replace("{statRegKnown}", fmt(regsum)).replace("{statRegAll}", fmt(german))
    h = h.replace('id="statgeo">', 'id="statgeo">' + barrows(countries, n12))
    h = h.replace('id="statreg">', 'id="statreg">' + barrows(regions, regsum or 1))
    h = h.replace('id="statperl">', 'id="statperl">' + barrows(st.get("perl", []), n12))
    # Short descriptions from tools/update-summaries.sh, [German, English].
    def modsum(name):
        text = cfg.get("summaries", {}).get(name, ["", ""])[lang == "en"]
        return '<span class="modsum">%s</span>' % esc(text) if text else ""

    modrows = "".join(
        '<tr><td>%s%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (esc(n), modsum(n), fmt(i), fmt(df), fmt(mo) if mo else "")
        for n, i, df, mo in st.get("modules", [])
    )
    h = h.replace('id="statmods">', 'id="statmods">' + modrows)

    # 4c) Applications page: one collapsible row per file in apps/. Up to APPS_FLAT
    #     files a plain list, beyond that a search field and one collapsed group
    #     per category, so the page length does not depend on the number of files.
    if 'id="applist">' in h:
        def txt(a, key):
            return esc((a.get(key + "_DE") if lang == "de" else None) or a.get(key, ""))

        def row(a, flat):
            tags = _html.escape(a.get("tags", ""), quote=True)
            return (
                '<details class="app" data-tags="%s"><summary><span class="apphd"><b>%s</b>%s</span>'
                '<span class="appsum">%s</span></summary><p>%s</p>%s<p>%s</p>'
                '<code class="cmd">set AppInstaller install %s</code></details>'
                % (tags, txt(a, "title"),
                   '<span class="appcat">%s</span>' % txt(a, "category") if flat else "",
                   txt(a, "summary"), txt(a, "description"),
                   "<p>%s %s</p>" % (esc(T["aMods"]), esc(", ".join(a["modules"]))) if a["modules"] else "",
                   esc(T["aCmd"]), txt(a, "title")))
        apps = sorted(cfg["apps"], key=lambda a: txt(a, "title").casefold())
        if len(apps) <= APPS_FLAT:
            out = "".join(row(a, True) for a in apps)
        else:
            groups = {}
            for a in apps:
                groups.setdefault(txt(a, "category"), []).append(a)
            # Files without a category come last.
            order = sorted(groups, key=lambda c: (not c, c.casefold()))
            label = _html.escape(T["aSearch"], quote=True)
            out = ('<input id="modsearch" type="search" placeholder="%s" aria-label="%s" hidden>'
                   '<p class="note" id="modcount" role="status">%s</p>' % (
                       label, label, esc(T["aCount"].replace("{n}", str(len(apps))))))
            out += "".join(
                '<details class="appgrp"><summary>%s <span class="appcat">(%d)</span></summary>%s</details>'
                % (c or esc(T["aOther"]), len(groups[c]), "".join(row(a, False) for a in groups[c]))
                for c in order)
        h = h.replace('id="applist">', 'id="applist">' + out)

    # 4d) Contributors page: all names plus the table of files, from
    #     data/contributors.json (tools/update-contributors.sh).
    if 'id="people">' in h:
        con = cfg["contributors"]
        names = sorted({n for f in con["files"] for n in f[1]}, key=str.casefold)
        # Full page address: a bare "#..." would be redirected to the start page below.
        here = ("/en/" if lang == "en" else "/") + "mitwirkende.html"
        h = h.replace('id="people">', 'id="people">' + "".join(
            '<a class="syschip" href="%s#by-%s">%s</a>' % (here, esc(n), esc(n)) for n in names))
        # Click on a name filters the table without JavaScript: the link targets a hidden line
        # above the table, :target shows that line, hides all rows (index.html) and shows this person's.
        idx = {n: i for i, n in enumerate(names)}
        h = h.replace("<!--byline-->", "".join(
            '<p class="by" id="by-%s">%s <b>%s</b> <a class="btn" href="%s#zustaendig">%s</a></p>'
            % (esc(n), esc(T["coOnly"]), esc(n), here, esc(T["coAll"])) for n in names))
        h = h.replace("</style>", "".join(
            "#by-%s:target~.statwrap .w%d:not([hidden]){display:var(--row)}\n"
            % (re.sub(r"([^\w-])", r"\\\1", n), i) for n, i in idx.items()) + "</style>", 1)

        def module(path):
            m = re.fullmatch(r"FHEM/\d\d_(.+)\.pm", path)
            return m.group(1) if m else ""

        def link(url, text):
            if not url:
                return esc(text)
            return '<a href="%s" target="_blank" rel="noopener"><u>%s\u00a0\u2197</u></a>' % (_html.escape(url, quote=True), esc(text))
        # Modules by name first, all other files behind them in their original order.
        files = sorted(con["files"], key=lambda f: (not module(f[0]), module(f[0]).casefold()))
        h = h.replace('id="filerows">', 'id="filerows">' + "".join(
            '<tr class="%s"><td>%s</td><td>%s%s</td><td>%s</td></tr>'
            % (" ".join("w%d" % idx[n] for n in who), esc(module(p) or p), esc(", ".join(who)),
               '<span class="wanted">%s</span>' % esc(T["coWanted"]) if orphan else "", link(board, area) + (" \u00b7 " + link(thread, "Thread") if thread else ""))
            for p, who, orphan, area, board, thread in files))
        # Modules without a permanent maintainer ("orphan" in MAINTAINER.txt), with description and
        # number of installations. Outdated modules, helper files and contrib/ are left out.
        used = {m[0]: m[1] for m in cfg["modules"]}
        wanted = []
        for p, who, orphan, area, board, thread in files:
            m = re.fullmatch(r"FHEM/\d\d_(.+?)(?:\.pm)?", p)
            if orphan and m and "deprecated" not in area:
                wanted.append((m.group(1), area, board, thread))
        wanted.sort(key=lambda w: w[0].casefold())
        h = h.replace('id="wantedrows">', 'id="wantedrows">' + "".join(
            "<tr><td>%s%s</td><td>%s</td><td>%s</td></tr>"
            % (esc(n), modsum(n), fmt(used[n]) if n in used else esc(T["coNoData"]),
               link(board, area) + (" \u00b7 " + link(thread, "Thread") if thread else ""))
            for n, area, board, thread in wanted))
        h = h.replace("{coWanted}", str(len(wanted)))
        h = h.replace("{coNames}", str(len(names) // 10 * 10))
        h = h.replace("{coDate}", esc(fmt_date(con["updated"], lang)))

    # 5) Kopf: Sprache, Titel und Beschreibung.
    titlekey = cfg["titlekey"]
    h = h.replace('<html lang="de">', '<html lang="%s">' % lang)
    h = h.replace(de["pageTitle"], T[titlekey])
    h = h.replace(de["metaDescription"], T[cfg["desckey"]])

    # canonical + og:url auf den jeweiligen Pfad (enden auf host/...").
    netpath = HOST.split("//", 1)[1] + "/"
    h = h.replace(netpath + '"', netpath + cfg["path"] + '"')
    if lang == "en":
        h = h.replace('property="og:locale" content="de_DE"', 'property="og:locale" content="en_US"')
        h = h.replace('property="og:locale:alternate" content="en_US"', 'property="og:locale:alternate" content="de_DE"')

    # 6) hreflang-Alternates (seitenabhaengig) nach dem robots-Meta.
    hreflang = (
        '\n<link rel="alternate" hreflang="de" href="%s">' % cfg["alt_de"]
        + '\n<link rel="alternate" hreflang="en" href="%s">' % cfg["alt_en"]
        + '\n<link rel="alternate" hreflang="x-default" href="%s">' % cfg["alt_de"]
    )
    h = h.replace(
        '<meta name="robots" content="index, follow">',
        '<meta name="robots" content="index, follow">' + hreflang,
    )
    if cfg.get("noindex"):
        h = h.replace('content="index, follow"', 'content="noindex, follow"')

    # 7) Navigation: auf der Statistikseite zeigen die Seiten-Anker nach Hause,
    #    und der Sprachumschalter bleibt auf der Statistikseite.
    if cfg["nav_home"]:
        prefix = "/" if lang == "de" else "/en/"
        h = re.sub(r'(<a\b[^>]*\bhref=")#(?!i-)', r"\1" + prefix + "#", h)
    # Sprachlinks pro Seite auf die passende Zielseite setzen (echte Links,
    # kein JS noetig) und die aktuelle Sprache im Summary anzeigen.
    h = h.replace('<a data-lang="de" href="/"', '<a data-lang="de" href="%s"' % cfg["lang_de"])
    h = h.replace('<a data-lang="en" href="/en/"', '<a data-lang="en" href="%s"' % cfg["lang_en"])
    if lang == "en":
        h = h.replace(
            '<summary class="langsum" aria-label="Sprache / Language">DE</summary>',
            '<summary class="langsum" aria-label="Sprache / Language">EN</summary>')

    # 8) FAQPage-Strukturdaten statisch einbacken (nur falls FAQ vorhanden).
    faq = [
        {"@type": "Question", "name": T["faq%ds" % n],
         "acceptedAnswer": {"@type": "Answer", "text": T["faq%dp" % n]}}
        for n in range(1, 7)
        if T.get("faq%ds" % n) and T.get("faq%dp" % n)
    ]
    if ('id="faqlist"' in h) or ('data-i18n="faqH3"' in h):
        ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": faq}, ensure_ascii=False)
        h = h.replace(
            "</head>",
            '<script type="application/ld+json" id="faq-ld">' + ld + "</script>\n</head>",
        )
    check_filled(h, "%s (%s)" % (cfg["path"] or "index.html", lang))
    return h


def check_filled(h, page):
    """Abort the build if a translatable element ended up without text."""
    empty = re.findall(r'<([a-z][a-z0-9]*)\b[^<>]*\bdata-i18n="([^"]+)"[^<>]*>\s*</\1>', h)
    if empty:
        raise SystemExit("build: leere Texte in %s: %s" % (page, ", ".join(k for _, k in empty)))


def cfg_for(kind, lang):
    if kind == "home":
        return {
            "path": "" if lang == "de" else "en/",
            "titlekey": "pageTitle", "desckey": "metaDescription",
            "nav_home": False,
            "alt_de": HOST + "/", "alt_en": HOST + "/en/",
            "lang_de": "/", "lang_en": "/en/",
        }
    # Unterseiten mit demselben Shell: Navbar-Anker zeigen nach Hause, der
    # Sprachumschalter bleibt auf der jeweiligen Unterseite.
    subpages = {
        "stats": ("statistik.html", "statPageTitle", "statMetaDescription"),
        "download": ("download.html", "dlPageTitle", "dlMetaDescription"),
        "apps": ("anwendungen.html", "appPageTitle", "appMetaDescription"),
        "contributors": ("mitwirkende.html", "coPageTitle", "coMetaDescription"),
        "imprint": ("impressum.html", "impPageTitle", "impMetaDescription"),
    }
    file_de, titlekey, desckey = subpages[kind]
    file_en = "en/" + file_de
    return {
        "path": file_de if lang == "de" else file_en,
        "titlekey": titlekey, "desckey": desckey,
        "nav_home": True,
        "apps": load_apps() if kind == "apps" else [],
        "summaries": load("data/summaries.json") if kind in ("stats", "contributors") else {},
        "modules": load("data/modules.json") if kind == "contributors" else [],
        "countryNames": load("data/countries-de.json") if kind == "stats" else {},
        "contributors": load("data/contributors.json") if kind == "contributors" else {},
        # Draft only: these pages name the association and people who have nothing
        # to do with this preview. Drop this line when the site moves to fhem.de.
        "noindex": kind in ("imprint", "contributors"),
        "alt_de": HOST + "/" + file_de, "alt_en": HOST + "/" + file_en,
        "lang_de": "/" + file_de, "lang_en": "/" + file_en,
    }


def sitemap(pages):
    today = date.today().isoformat()
    urls = ""
    for loc, alt_de, alt_en in pages:
        urls += (
            "  <url>\n"
            "    <loc>%s</loc>\n" % loc
            + '    <xhtml:link rel="alternate" hreflang="de" href="%s"/>\n' % alt_de
            + '    <xhtml:link rel="alternate" hreflang="en" href="%s"/>\n' % alt_en
            + '    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>\n' % alt_de
            + "    <lastmod>%s</lastmod>\n" % today
            + "  </url>\n"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + urls + "</urlset>\n"
    )


def preview_hash(page):
    """Fingerprint of what vorschau.png shows: header, hero without the clickable
    cards, the strip below, their styles and the living room picture."""
    css = re.sub(r"/\*compare\*/.*?/\*/compare\*/", "", page[page.index("<style"):page.index("</style>")], flags=re.S)
    rules = re.findall(r"[^{}]*(?::root|header|nav|\.(?:hero|band|copy|art|btn|tag|logo|brand|actions)\b|h1)[^{}]*\{[^}]*\}", css)
    start = page.index("<header")
    seen = page[start:page.index("</div>", page.index('<div class="band">'))]
    seen = re.sub(r'<details name="room".*?</details>|<div class="badge".*?</div>|\bhref="(?!#i-)[^"]*"', "", seen, flags=re.S)
    with open(os.path.join(ROOT, "raum.svg"), "rb") as f:
        return hashlib.sha256("\n".join(rules + [seen]).encode("utf-8") + f.read()).hexdigest()


def main():
    tpl = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    # Shell an <main> aufteilen: pre endet mit dem oeffnenden <main>-Tag,
    # post beginnt mit </main>.
    A = "<main id=\"start\">"
    i = tpl.index(A)
    j = tpl.index("</main>")
    pre = tpl[:i + len(A)]
    home_inner = tpl[i + len(A):j]
    post = tpl[j:]
    stats_inner = open(os.path.join(ROOT, "pages", "statistik.html"), encoding="utf-8").read()
    dl_inner = open(os.path.join(ROOT, "pages", "download.html"), encoding="utf-8").read()

    imp_inner = open(os.path.join(ROOT, "pages", "impressum.html"), encoding="utf-8").read()

    app_inner = open(os.path.join(ROOT, "pages", "anwendungen.html"), encoding="utf-8").read()
    con_inner = open(os.path.join(ROOT, "pages", "mitwirkende.html"), encoding="utf-8").read()
    # Copy buttons shared by all pages that show commands.
    copy = open(os.path.join(ROOT, "pages", "copy.inc.html"), encoding="utf-8").read().rstrip("\n")
    dl_inner = dl_inner.replace("<!--copy-->", copy)
    app_inner = app_inner.replace("<!--copy-->", copy)

    de, en = load("lang/de.json"), load("lang/en.json")
    systems = load("data/systems.json")
    release = load("data/release.json")
    try:
        stats = load("data/stats.json")
    except FileNotFoundError:
        stats = None
    try:
        statistics = load("data/statistics.json")
    except FileNotFoundError:
        statistics = None

    jobs = [
        ("index.html", "home", "de", home_inner),
        (os.path.join("en", "index.html"), "home", "en", home_inner),
        ("statistik.html", "stats", "de", stats_inner),
        (os.path.join("en", "statistik.html"), "stats", "en", stats_inner),
        ("download.html", "download", "de", dl_inner),
        (os.path.join("en", "download.html"), "download", "en", dl_inner),
        ("anwendungen.html", "apps", "de", app_inner),
        (os.path.join("en", "anwendungen.html"), "apps", "en", app_inner),
        ("mitwirkende.html", "contributors", "de", con_inner),
        (os.path.join("en", "mitwirkende.html"), "contributors", "en", con_inner),
        ("impressum.html", "imprint", "de", imp_inner),
        (os.path.join("en", "impressum.html"), "imprint", "en", imp_inner),
    ]
    # Render everything first, so a failing check leaves the old dist/ intact.
    pages = [
        (outfile, render(lang, pre, inner, post, de, en, systems, release, stats, statistics, cfg_for(kind, lang)))
        for outfile, kind, lang, inner in jobs
    ]
    # vorschau.png is a screenshot, so it does not follow changes by itself.
    stamp = os.path.join(ROOT, "tools", "preview.sha256")
    current = preview_hash(pages[0][1])
    if "--stamp-preview" in sys.argv[1:]:
        with open(stamp, "w", encoding="utf-8") as f:
            f.write(current + "\n")
    old = open(stamp, encoding="utf-8").read().strip() if os.path.exists(stamp) else ""
    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    os.makedirs(os.path.join(DIST, "en"))
    for outfile, page in pages:
        open(os.path.join(DIST, outfile), "w", encoding="utf-8").write(page)

    for a in ASSETS:
        src = os.path.join(ROOT, a)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(DIST, a))
    for d in DATADIRS:
        shutil.copytree(os.path.join(ROOT, d), os.path.join(DIST, d))

    open(os.path.join(DIST, "robots.txt"), "w", encoding="utf-8").write(
        "User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n" % HOST)
    open(os.path.join(DIST, "sitemap.xml"), "w", encoding="utf-8").write(sitemap([
        (HOST + "/", HOST + "/", HOST + "/en/"),
        (HOST + "/en/", HOST + "/", HOST + "/en/"),
        (HOST + "/statistik.html", HOST + "/statistik.html", HOST + "/en/statistik.html"),
        (HOST + "/en/statistik.html", HOST + "/statistik.html", HOST + "/en/statistik.html"),
        (HOST + "/download.html", HOST + "/download.html", HOST + "/en/download.html"),
        (HOST + "/en/download.html", HOST + "/download.html", HOST + "/en/download.html"),
        (HOST + "/anwendungen.html", HOST + "/anwendungen.html", HOST + "/en/anwendungen.html"),
        (HOST + "/en/anwendungen.html", HOST + "/anwendungen.html", HOST + "/en/anwendungen.html"),
    ]))

    print("build: dist/ geschrieben (Start + Statistik + Download + Anwendungen + Mitwirkende + Impressum, je de/en, Assets, robots.txt, sitemap.xml) fuer HOST=%s" % HOST)

    if old != current:
        print("build: ACHTUNG, vorschau.png ist veraltet, bitte tools/update-preview.sh ausfuehren")


if __name__ == "__main__":
    main()
