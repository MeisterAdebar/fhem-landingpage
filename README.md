# FHEM Landingpage (Design-Entwurf)

Ein Community-Entwurf für eine modernere Startseite von [fhem.de](https://fhem.de).
Kein offizielles Projekt des FHEM e.V., sondern ein Vorschlag zur Diskussion im Forum.

![Vorschau der Startseite](vorschau.png)

## Herkunft

Der erste Entwurf stammt von **Daniel (Shadow3561)** aus dem FHEM-Forum. Darauf
aufbauend wurden die fehlenden Inhalte von fhem.de ergänzt, eine Icon-Sprache,
eine Sprachumschaltung und weitere Abschnitte hinzugefügt.

Diskussion: [Forum-Thread „Die Zukunft von FHEM"](https://forum.fhem.de/)

## Was drin ist

- **Statische Seite** aus einer Vorlage (`index.html`), Inline-CSS und wenig Vanilla-JS,
  kein Framework, kein CDN, keine Web-Fonts, keine Tracker.
- **Inline-SVG-Icons** über ein `<symbol>`-Sprite (`currentColor`), auf jedem Gerät gleich.
- **DE/EN zweisprachig:** Ein Build-Schritt rendert aus der Vorlage acht fertige,
  crawlbare Seiten (Start, Download, Statistik, Impressum), Deutsch unter `/` und
  Englisch unter `/en/`, jeweils mit `hreflang`-Alternates. Die Texte liegen in Übersetzungsdateien (`lang/de.json`,
  `lang/en.json`, Deutsch als Rückfall), die Systemliste in
  `data/systems.json`. Der Inhalt ist in die Seiten eingebacken.
- **Ohne JavaScript nutzbar:** auch Handy-Menü und Sprachwahl. JavaScript ergänzt nur
  Kopierknöpfe (Download) sowie Suche und Sortierung der Modultabelle (Statistik).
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
- **Unterseiten:** Download, Statistik (Momentaufnahme von fhem.de) und Impressum.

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

## Mitarbeiten

Regeln, Aufbau und Gestaltungsentscheidungen stehen in [AGENTS.md](AGENTS.md).

## Hinweise

- Die Bilder von FHEM Tablet UI und smartVISU werden von `fhem.de` geladen und sind dort
  rechtlich beheimatet. Alles andere liegt in diesem Repository, die übrigen Bilder der
  Oberflächen zeigen die mitgelieferte Demo von FHEM 6.5.
- Dies ist ein Gestaltungsentwurf. Inhalte sind an fhem.de angelehnt und sollten vor
  einem echten Einsatz fachlich gegengelesen werden.

## Lizenz

FHEM selbst steht unter der GPL v2. Für diesen Entwurf ist noch keine Lizenz
festgelegt; bei Interesse an einer Weiterverwendung bitte im Forum melden.
