# AGENTS.md

Regeln und Entscheidungen für alle, die an dieser Seite weiterarbeiten, ob Mensch
oder KI-Agent. Was das Projekt ist, steht in der `README.md`. Hier steht, wie daran
gearbeitet wird und warum manches so ist, wie es ist.

## Ziel und Rahmen

- Community-Entwurf, wie fhem.de aussehen könnte. Keine offizielle Seite des FHEM e.V.
- Alles wird so vorbereitet, dass eine spätere Übernahme leicht fällt. Bis dahin gibt
  es keinen Live-Betrieb: kein Cron, keine automatischen Aktualisierungen.
- Die Seite soll modern, schnell und für Einsteiger verständlich sein.

## Technische Leitlinien

- Statische Seite. Kein Framework, kein CDN, keine Web-Fonts (Systemschrift), keine
  Tracker, keine Cookies.
- **Alles Wesentliche funktioniert ohne JavaScript:** Navigation, Handy-Menü
  (Checkbox), Sprachwahl (`<details>` mit echten Links), sämtliche Inhalte.
- JavaScript nur als Zugabe. Derzeit: Menü nach Klick schließen, Kopierknöpfe
  (Download), Suche und Sortierung der Modultabelle (Statistik). Bedienelemente, die
  JavaScript brauchen, bleiben ohne JavaScript unsichtbar.
- Icons kommen aus dem Inline-SVG-Sprite in `index.html` (`<use href="#i-…">`,
  `currentColor`), keine Unicode-Symbole oder Icon-Fonts.
- Diagramme sind reines HTML/CSS: Balken statt Torten, Werte immer auch als Text.

## Aufbau

| Pfad | Inhalt |
|---|---|
| `index.html` | Startseite und gemeinsamer Rahmen aller Seiten (Kopf, Navigation, Fuß, CSS, Icons) |
| `pages/*.html` | `<main>`-Inhalt der Unterseiten Download, Statistik, Impressum |
| `lang/de.json`, `lang/en.json` | alle Texte, gleiche Schlüssel in beiden Dateien |
| `data/systems.json` | unterstützte Systeme (Name, Kategorie, Wiki-Link) |
| `data/release.json` | aktuelle FHEM-Version, einzige Stelle dafür |
| `data/stats.json`, `statistics.json`, `modules.json` | Momentaufnahmen für Modulzahl und Statistikseite |
| `img/` | Bilder der Oberflächen (WebP, 1050 × 600) |
| `tools/build.py` | erzeugt `dist/` mit acht Seiten (vier je Sprache), `robots.txt`, `sitemap.xml` |
| `tools/update-*.sh` | holen neue Zahlen, nur bei Bedarf von Hand starten |

`dist/` wird erzeugt. Nie von Hand ändern und nicht einchecken.

```sh
python3 tools/build.py
cd dist && python3 -m http.server 8000
```

Jede Änderung an Texten, Version oder Zahlen braucht einen neuen Build.

## Häufige Aufgaben

- **Text ändern:** immer in beiden Sprachdateien. In der Vorlage bleiben Elemente mit
  `data-i18n="schluessel"` leer, der Build füllt sie und bricht ab, wenn eines leer
  bleibt. In Attributen und Skripten der Seiten `{t:schluessel}` verwenden.
- **System ergänzen:** Eintrag in `data/systems.json` (`cat`: `standard`, `brand`,
  `kind` oder `service`; für Gattungsbegriffe zusätzlich `name_en`) und Beschreibung `sys_<Name>` in beiden
  Sprachdateien. Sortiert wird beim Build.
- **Neue FHEM-Version:** nur `data/release.json`.
- **Zahlenzeile unter „Was ist FHEM?“:** kommt beim Build aus `release.json`, `stats.json` und
  `statistics.json`. In Texten wird die Modulzahl auf volle Zehner abgerundet.
- **Neue Unterseite:** Fragment in `pages/`, dazu in `tools/build.py` die Einträge in
  `cfg_for`, `jobs` und der Sitemap, plus Titel und Beschreibung in beiden Sprachen.

## Gestaltung

- **Farben** nur über die CSS-Variablen in `:root`, immer mit hellem und dunklem Wert.
  Der Dunkelmodus folgt der Systemeinstellung, einen Schalter gibt es nicht.
- **Farbvergleich (vorübergehend):** Unten auf jeder Seite lässt sich der helle Hintergrund
  zwischen Neutral (Voreinstellung) und Creme umschalten, reines CSS. Ist entschieden, die Farben in `:root`
  übernehmen und den Block `<!--compare-->` in `index.html`, die Texte `cmp…` und `COMPARE`
  in `tools/build.py` entfernen.
- **Kontrast:** mindestens 4,5:1 für normalen Text, 3:1 für große Schrift, hell und dunkel.
- **Beispiele „Im Alltag“:** Je ein kleines Inline-SVG im Stil des Wohnzimmerbilds, links der
  Auslöser, rechts die Reaktion, darunter ein kurzer Satz (`m1p` bis `m3p`).
  Die Sätze unterschiedlich bauen, nicht dreimal „Wenn …“.
- **Ausrichtung:** Überschriften, Einleitungen und Hinweistexte (`.note`) sind zentriert.
  Die kleinen Zeilen über den Überschriften (`.tag`) bleiben bewusst links.
- **Breakpoints:** 767,98 / 991,98 / 1199,98 px wie Bootstrap 5.
- **Startbild:** Am Handy und am Tablet im Hochformat steht das Bild unter dem Text und zeigt
  das ganze Zimmer, sonst daneben.
- **Handy-Menü** (unter 992 px): Links zentriert in zwei Spalten, ab 560 px drei,
  Forum-Knopf darunter. Die Sprachwahl steht links neben dem Burger.
- **Hintergründe:** Abschnitte wechseln zwischen neutral und grün (`.tint`), nie zwei gleiche hintereinander.
- **Kompakt halten:** Lange Listen als Chips oder kurze Zeile statt als viele Kacheln.
  Umfangreiches gehört auf eine eigene Seite, nicht auf die Startseite.

## Inhalte

- Kurz, konkret und ohne Fachjargon. Keine freistehenden Gedankenstriche, stattdessen
  Komma, Doppelpunkt oder Punkt.
- **Keine Cloud nötig:** Dass FHEM zum Betrieb keine Cloud braucht, muss auf der Startseite
  gut sichtbar bleiben. Darauf legt Rudolf König besonderen Wert. Derzeit steht es im
  Streifen unter dem Startbild (`band0`), unter „Was FHEM besonders macht“ (`f0`) und in
  den häufigen Fragen (`faq2p`). Dabei ehrlich bleiben: Einzelne Dienste (z. B. Telegram,
  Alexa) und Updates brauchen Internet, deshalb nicht „cloudlos“ oder „100 % lokal“ schreiben.
- Begriffe sauber trennen: MQTT ist ein Protokoll, Zigbee2MQTT und Tasmota sind Software
  oder Firmware, Shelly ist ein Hersteller. Unter „Systeme“ zeigen die vier großen Karten
  nur Standards (Zigbee, Z-Wave, KNX, MQTT). Die Chip-Liste ist nach Art gruppiert:
  Standards, Hersteller, Gerätearten, Software und Dienste.
- Externe Links öffnen in einem neuen Tab (`target="_blank" rel="noopener"`). Vor dem
  Einbau prüfen, ob die Adresse erreichbar ist.
- Keine privaten Daten in Texten, Beispielen oder Screenshots.
- Oberflächen: Bilder gibt es nur vom Web-Frontend (FHEMWEB) und von FHEM Studio, sie liegen
  in `img/`. Alle anderen Oberflächen stehen darunter nur als Link, das spart Pflege. Neue
  Bilder in heller Darstellung und mit ausgeblendetem Menü, und nur aus Demos
  (`fhem.cfg.demo` oder die verlinkten Live-Demos), nie aus einer privaten Installation.

## Prüfen vor dem Veröffentlichen

1. Build läuft ohne Fehler, beide Sprachdateien haben dieselben Schlüssel.
2. Alle acht Seiten am Handy, Tablet und Desktop ansehen, hell und dunkel: nichts ragt
   über den Rand, keine leeren Texte, keine Fehler in der Konsole.
3. Dasselbe mit abgeschaltetem JavaScript, inklusive Handy-Menü per Tastatur.
4. Geänderte Links und Funktionen ausprobieren.

## Zusammenarbeit

- Kleine Schritte: ein Thema, eine Änderung, ein Commit. Nichts nebenbei umbauen.
- Größere Umgestaltungen erst als Vorschlag zeigen, dann umsetzen.
- Veröffentlichen, Push und Pull Request nur nach ausdrücklicher Freigabe, jedes Mal neu.
- Commit-Texte auf Deutsch.
- Neue Code-Kommentare auf Englisch.

## Bei einer Übernahme nach fhem.de

- `HOST` in `tools/build.py` und die Adressen im Kopf von `index.html` auf die neue Domain
  umstellen, dann neu bauen.
- Im Impressum den Entwurfshinweis (`impDraft`) und in `cfg_for` das `noindex` entfernen.
- Inhalte fachlich gegenlesen, Lizenz und Bildrechte klären.
- Entscheiden, ob Version und Statistik automatisch aktualisiert werden sollen.

## Noch offen

- HomePulse verlinkt vorübergehend auf den Forum-Thread. Auf Wiki oder Repo umstellen, sobald es eine Seite gibt.
- Ein neues Titelbild.
