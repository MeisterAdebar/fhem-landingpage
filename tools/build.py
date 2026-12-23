#!/usr/bin/env python3
# Baut aus der Vorlage index.html plus den Sprach- und Datendateien zwei fertig
# gerenderte, crawlbare Seiten: / (deutsch) und /en/ (englisch). Der Inhalt wird
# eingebacken (kein leerer Body fuer JS-lose Crawler/Scraper), das JavaScript
# bleibt als Progressive Enhancement fuer Suche/Filter erhalten. Zusaetzlich
# entstehen robots.txt und sitemap.xml mit hreflang-Alternates.
#
# Quelle bleibt eine: Texte in lang/de.json + lang/en.json, Systemliste in
# data/systems.json, Version in data/release.json, Modulzahl in data/stats.json.
#
# Aufruf aus beliebigem Verzeichnis:  python3 tools/build.py
# Ergebnis liegt in  dist/  und wird so deployt wie html/ (siehe tools/deploy-Hinweis).
#
# HOST ist die Zieladresse. Bei einer echten Uebernahme nur diese eine Zeile auf
# die finale Domain aendern, dann neu bauen.
import html as _html
import json
import os
import shutil
from datetime import date

HOST = "https://fhem-design.tailcab18f.ts.net"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
CATS = ["all", "radio", "building", "media", "devices", "energy"]
ASSETS = ["raum.svg", "vorschau.png"]
DATADIRS = ["lang", "data"]


def load(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return json.load(f)


def esc(s):
    return _html.escape(str(s), quote=False)


def with_stats(s, modules):
    return str(s).replace("{modules}", str(modules) if modules is not None else "400+")


def render(lang, tpl, de, en, systems, release, stats):
    """lang: 'de' oder 'en'. Gibt das fertige HTML zurueck."""
    T = dict(de)
    if lang == "en":
        T.update(en)
    modules = (stats or {}).get("modules")
    path = "" if lang == "de" else "en/"
    h = tpl

    # 1) Alle data-i18n-Elemente fuellen (sie sind in der Vorlage leer).
    for k, v in T.items():
        anchor = 'data-i18n="%s">' % k
        if anchor in h:
            h = h.replace(anchor, anchor + with_stats(v, modules))

    # 2) Filterknoepfe vorrendern.
    fils = "".join(
        '<button class="filter" data-cat="%s" aria-pressed="%s">%s</button>'
        % (c, "true" if c == "all" else "false", esc(T.get("cat_" + c, c)))
        for c in CATS
    )
    h = h.replace('id="filters">', 'id="filters">' + fils)

    # 3) Systemliste + Zaehler vorrendern (alle sichtbar, Filter 'all').
    def sysitem(o):
        inner = '<h3>%s</h3><p>%s</p><small>%s</small>' % (
            esc(o["name"]), esc(T.get("sys_" + o["name"], "")), esc(T.get("cat_" + o["cat"], o["cat"])))
        if o.get("wiki"):
            return '<a class="system" href="%s" rel="noopener">%s</a>' % (esc(o["wiki"]), inner)
        return '<article class="system">%s</article>' % inner
    sysitems = "".join(sysitem(o) for o in systems)
    h = h.replace('id="systems">', 'id="systems">' + sysitems)
    count = "%d%s" % (len(systems), T.get("countSuffix", ""))
    h = h.replace('aria-live="polite">', 'aria-live="polite">' + esc(count))

    # 4) Download-Block aus release.json.
    v = release["version"]
    base = release.get("base", "")
    ver = "Version %s%s" % (v, (" \u00b7 " + release["date"]) if release.get("date") else "")
    h = h.replace('id="dlver">', 'id="dlver">' + esc(ver))
    pkg = "".join(
        '<a href="%s">%s</a>' % (esc(base + "fhem-%s.%s" % (v, ext)), esc("fhem-%s.%s" % (v, ext)))
        for ext in ("deb", "tar.gz", "zip")
    )
    h = h.replace('id="dlpkg">', 'id="dlpkg">' + pkg)
    inst = "sudo dpkg -i fhem-%s.deb\nsudo apt-get -f install" % v
    h = h.replace('id="dlinstall">', 'id="dlinstall">' + esc(inst))
    # Versionsnummer in statischen Code-Bloecken (zentral aus release.json).
    h = h.replace("{version}", v)

    # 5) Kopf: Sprache, Titel, Beschreibung, URLs, Locale.
    h = h.replace('<html lang="de">', '<html lang="%s">' % lang)
    if lang == "en":
        h = h.replace(de["pageTitle"], en["pageTitle"])
        h = h.replace(de["metaDescription"], en["metaDescription"])
    # canonical + og:url auf die jeweilige Seite (nur diese enden auf ts.net/").
    netpath = HOST.split("//", 1)[1] + "/"
    h = h.replace(netpath + '"', netpath + path + '"')
    if lang == "en":
        h = h.replace('property="og:locale" content="de_DE"', 'property="og:locale" content="en_US"')
        h = h.replace('property="og:locale:alternate" content="en_US"', 'property="og:locale:alternate" content="de_DE"')

    # 6) hreflang-Alternates (gleich fuer beide Seiten) nach dem robots-Meta.
    hreflang = (
        '\n<link rel="alternate" hreflang="de" href="%s/">' % HOST
        + '\n<link rel="alternate" hreflang="en" href="%s/en/">' % HOST
        + '\n<link rel="alternate" hreflang="x-default" href="%s/">' % HOST
    )
    h = h.replace(
        '<meta name="robots" content="index, follow">',
        '<meta name="robots" content="index, follow">' + hreflang,
    )

    # 7) FAQPage-Strukturdaten statisch einbacken (id=faq-ld; das Script
    #    ueberschreibt sie zur Laufzeit identisch, also keine Dublette).
    faq = [
        {"@type": "Question", "name": T["faq%ds" % n],
         "acceptedAnswer": {"@type": "Answer", "text": T["faq%dp" % n]}}
        for n in range(1, 6)
        if T.get("faq%ds" % n) and T.get("faq%dp" % n)
    ]
    ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": faq}, ensure_ascii=False)
    h = h.replace(
        "</head>",
        '<script type="application/ld+json" id="faq-ld">' + ld + "</script>\n</head>",
    )
    return h


def sitemap():
    today = date.today().isoformat()
    urls = ""
    for loc in (HOST + "/", HOST + "/en/"):
        urls += (
            "  <url>\n"
            "    <loc>%s</loc>\n" % loc
            + '    <xhtml:link rel="alternate" hreflang="de" href="%s/"/>\n' % HOST
            + '    <xhtml:link rel="alternate" hreflang="en" href="%s/en/"/>\n' % HOST
            + '    <xhtml:link rel="alternate" hreflang="x-default" href="%s/"/>\n' % HOST
            + "    <lastmod>%s</lastmod>\n" % today
            + "  </url>\n"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + urls + "</urlset>\n"
    )


def main():
    tpl = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    de, en = load("lang/de.json"), load("lang/en.json")
    systems = sorted(load("data/systems.json"), key=lambda o: o["name"].casefold())
    release = load("data/release.json")
    try:
        stats = load("data/stats.json")
    except FileNotFoundError:
        stats = None

    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    os.makedirs(os.path.join(DIST, "en"))

    open(os.path.join(DIST, "index.html"), "w", encoding="utf-8").write(
        render("de", tpl, de, en, systems, release, stats))
    open(os.path.join(DIST, "en", "index.html"), "w", encoding="utf-8").write(
        render("en", tpl, de, en, systems, release, stats))

    for a in ASSETS:
        src = os.path.join(ROOT, a)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(DIST, a))
    for d in DATADIRS:
        shutil.copytree(os.path.join(ROOT, d), os.path.join(DIST, d))

    open(os.path.join(DIST, "robots.txt"), "w", encoding="utf-8").write(
        "User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n" % HOST)
    open(os.path.join(DIST, "sitemap.xml"), "w", encoding="utf-8").write(sitemap())

    print("build: dist/ geschrieben (de, en/, Assets, robots.txt, sitemap.xml) fuer HOST=%s" % HOST)


if __name__ == "__main__":
    main()
