# FHEM Landingpage (Design-Entwurf)

[English](README.md) | **Deutsch**

Ein Community-Entwurf für eine modernere Startseite von [fhem.de](https://fhem.de).
Kein offizielles Projekt des FHEM e.V., sondern ein Vorschlag zur Diskussion im Forum.

![Vorschau der Startseite](preview.png)

## Herkunft

Der erste Entwurf stammt von **Daniel (Shadow3561)** aus dem FHEM-Forum. Darauf
aufbauend wurden die fehlenden Inhalte von fhem.de ergänzt, eine Icon-Sprache,
eine Sprachumschaltung und weitere Abschnitte hinzugefügt.

Diskussion: [Forum-Thread „Neue Startseite für fhem.de: ist das überhaupt gewollt?“](https://forum.fhem.de/index.php?topic=146256.0)

## Was drin ist

- **Statische Seite** aus einer Vorlage (`index.html`), Inline-CSS und wenig Vanilla-JS,
  kein Framework, kein CDN, keine Web-Fonts, keine Tracker.
- **Inline-SVG-Icons** über ein `<symbol>`-Sprite (`currentColor`), auf jedem Gerät gleich.
- **DE/EN zweisprachig:** Ein Build-Schritt rendert aus der Vorlage vierzehn fertige,
  crawlbare Seiten (Start, Download, Anwendungen, Statistik, Mitwirkende, Impressum, 404), Deutsch unter `/` und
  Englisch unter `/en/`, jeweils mit `hreflang`-Alternates. Die Texte liegen in Übersetzungsdateien (`lang/de.json`,
  `lang/en.json`, Deutsch als Rückfall), die Systemliste in
  `data/systems.json`. Der Inhalt ist in die Seiten eingebacken.
- **Ohne JavaScript nutzbar:** auch Smartphone-Menü und Sprachwahl. JavaScript ergänzt nur
  Kopierknöpfe (Download, Anwendungen), Suche und Sortierung der Modultabelle (Statistik), das Schließen
  von Menü und Infokarten sowie den Sprachwechsel an derselben Textstelle.
- **Heller und dunkler Modus** nach Systemeinstellung.
- **Zentrale Daten:** die aktuelle Version (Nummer, Datum, Download-Dateien, Install-Befehl)
  wird an einer Stelle in `data/release.json` gepflegt. Die Modulanzahl im Text kommt aus
  `data/stats.json` und wird mit `tools/update-stats.sh` direkt aus dem SVN gezählt
  (Dateien `NN_*.pm` in `trunk/fhem/FHEM`).
- **SEO:** Meta-Beschreibung, Open Graph und Twitter Card je Sprache, `canonical`,
  JSON-LD (Organization, SoftwareApplication, FAQPage) sowie `robots.txt` und
  `sitemap.xml` entstehen beim Build.
- **Startseite:** Einstieg, Möglichkeiten, Unter der Haube, Oberflächen, Systeme
  (Zigbee, KNX, Z-Wave, Homematic und eine kompakte Liste weiterer), Hardware, Hilfe/FAQ.
- **Unterseiten:** Download, Anwendungen (für den AppInstaller, Dateien in `apps/`), Statistik
  (Momentaufnahme von fhem.de), Mitwirkende (aus der MAINTAINER.txt) und Impressum.

## Bauen und ansehen

Der Build erzeugt aus der Vorlage und den Daten das fertige Verzeichnis `dist/`
(deutsche Seiten, `en/`, Assets, `robots.txt`, `sitemap.xml`):

```sh
python3 tools/build.py
cd dist && python3 -m http.server 8000
# dann http://localhost:8000/ (deutsch) bzw. http://localhost:8000/en/ (englisch)
```

Die Zieladresse steht als `HOST`-Konstante oben in `tools/build.py`; für einen
echten Einsatz dort auf die finale Domain ändern und neu bauen, dann stimmen
`canonical`, Open Graph, `hreflang` und `sitemap.xml`.

## Betrieb auf einem Server

Für einen späteren Betrieb ist ein nächtlicher Ablauf vorbereitet, im Entwurf läuft er nicht:

- `tools/nightly.sh WEBROOT` holt den jüngsten Commit mit einem Tag `release*` aus dem Repo und ruft
  dann `tools/update-all.sh` auf. Commits ohne Tag gehen nicht online.
- `tools/update-all.sh [WEBROOT]` holt Statistik, Modulzahl, Betreuer und FHEM-Version, baut und prüft
  die Seite und kopiert geänderte Dateien. Klappt etwas nicht, bleibt der alte Stand stehen.

Für unbekannte Adressen sollte der Webserver `404.html` ausliefern, unter `/en/` die `en/404.html`. In nginx:

```nginx
error_page 404 /404.html;
location /en/ { error_page 404 /en/404.html; }
```

Für den nächtlichen Ablauf sind git, Python 3, curl und ein Cronjob nötig. Die Einrichtung steht oben in `tools/nightly.sh`.

## Mitarbeiten

Regeln, Aufbau und Gestaltungsentscheidungen stehen in [AGENTS.md](AGENTS.md).

## Hinweise

- Die Bilder der Oberflächen sind eigene Aufnahmen aus FHEM-Demos mit erfundenen Daten.
- Dies ist ein Gestaltungsentwurf. Inhalte sind an fhem.de angelehnt und sollten vor
  einem echten Einsatz fachlich gegengelesen werden.

## Lizenz

FHEM selbst steht unter der GPL v2. Für diesen Entwurf ist noch keine Lizenz
festgelegt; bei Interesse an einer Weiterverwendung bitte im Forum melden.
