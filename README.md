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

- **Statische Seite** (`index.html`), Inline-CSS und Vanilla-JS, kein Framework,
  kein CDN, keine Web-Fonts, keine Tracker.
- **Inline-SVG-Icons** über ein `<symbol>`-Sprite (`currentColor`), auf jedem Gerät gleich.
- **DE/EN-Umschaltung** (`?lang=en`), Deutsch als Rückfall. Die Texte liegen in
  Übersetzungsdateien (`lang/de.json`, `lang/en.json`), die durchsuchbare Systemliste
  in `data/systems.json`; alles wird per `fetch` geladen.
- **Zentrale Daten:** die aktuelle Version (Nummer, Datum, Download-Dateien, Install-Befehl)
  wird an einer Stelle in `data/release.json` gepflegt. Die Modulanzahl im Text kommt aus
  `data/stats.json` und wird mit `tools/update-stats.sh` direkt aus dem SVN gezählt
  (Dateien `NN_*.pm` in `trunk/fhem/FHEM`).
- Abschnitte: Einstieg, Möglichkeiten, Unter der Haube, Oberflächen,
  **Die wichtigsten Einbindungen** (MQTT, Zigbee2MQTT, Tasmota, ebusd, Homematic,
  Shelly, Z-Wave, FRITZ!Box), durchsuchbare Systemliste, Hardware, Download, Hilfe/FAQ.

## Ansehen

Keine Installation nötig, einfach `index.html` im Browser öffnen.
Für lokale Tests mit korrekten Pfaden z. B.:

```sh
python3 -m http.server 8000
# dann http://localhost:8000/ aufrufen
```

Die englische Fassung: `?lang=en` an die URL anhängen.

## Hinweise

- Die sechs Screenshots der Oberflächen werden von `fhem.de` geladen und sind dort
  rechtlich beheimatet. Alles andere ist in dieser Datei enthalten.
- Dies ist ein Gestaltungsentwurf. Inhalte sind an fhem.de angelehnt und sollten vor
  einem echten Einsatz fachlich gegengelesen werden.

## Lizenz

FHEM selbst steht unter der GPL v2. Für diesen Entwurf ist noch keine Lizenz
festgelegt; bei Interesse an einer Weiterverwendung bitte im Forum melden.
