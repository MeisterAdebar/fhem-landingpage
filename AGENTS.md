# AGENTS.md

Rules and decisions for everyone who continues to work on this site, whether human or
AI agent. `README.md` (English) and `README.de.md` (German) explain what the project is, always
change both. This file explains how we work on it and why some things are the way they are.

## Goal and scope

- Community draft of what fhem.de could look like. Not an official site of FHEM e.V.
- Everything is prepared so that a later handover is easy. Until then there is no
  production operation: no cron, no automatic updates. `tools/nightly.sh` is ready for the server that
  hosts the site after a handover: it takes the youngest commit with a `release*` tag from the repository and
  refreshes the figures. Neither may depend on somebody running scripts on the server by hand.
- The site should be modern, fast and easy to understand for beginners.

## Technical guidelines

- Static site. No framework, no CDN, no web fonts (system font), no trackers, no cookies.
- **Everything essential works without JavaScript:** navigation, mobile menu (checkbox),
  language selection (`<details>` with real links), all content.
- JavaScript is only an extra. Currently: closing the menu and the language selection after a click on a link, with a tap elsewhere or Escape, hiding the header on phones when scrolling down, underlining the menu link of the section in view, copy buttons
  (download, applications), search and sorting of the module table (statistics), closing the cards in the
  living room picture with Escape or a tap outside the picture, keeping the reading position when the
  language is switched (both languages need the same page structure for this). Controls that need
  JavaScript stay hidden without it.
- **Objections to existing JavaScript:** the scripts listed above are there on purpose. Whoever wants one
  removed gives the reason and shows a working solution for the same problem without it. "No JavaScript"
  alone is not a reason, since everything essential works without it anyway.
- Icons come from the inline SVG sprite in `index.html` (`<use href="#i-…">`,
  `currentColor`), no Unicode symbols or icon fonts.
- Charts are plain HTML/CSS: bars instead of pies, values always shown as text too.

## Structure

| Path | Content |
|---|---|
| `index.html` | start page and shared frame of all pages (header, navigation, footer, CSS, icons) |
| `pages/*.html` | `<main>` content of the subpages download, applications, statistics, contributors, legal notice and `404.html`; `copy.inc.html` is the shared copy button script |
| `lang/de.json`, `lang/en.json` | all texts, same keys in both files |
| `data/systems.json` | supported systems (name, category, wiki link) |
| `room.svg`, `room-light.svg` | living room picture and the light that brightens it |
| `data/room.json` | clickable objects in the living room picture: position, size, links |
| `data/release.json` | current FHEM version, the only place for it; `tools/update-release.sh` finds a new release by its SVN tag |
| `data/stats.json`, `statistics.json`, `modules.json`, `models.json` | snapshots for the module count and the statistics page |
| `data/countries-de.json` | German country names by ISO code, for the statistics page |
| `data/summaries.json` | short module descriptions, collected from the FHEM release by `tools/update-summaries.sh` |
| `data/contributors.json` | maintainers and files, collected from MAINTAINER.txt on fhem.de by `tools/update-contributors.sh` |
| `apps/*.fhem` | applications for the AppInstaller, in its original file format |
| `img/` | pictures of the user interfaces (WebP, 2100 × 1200) |
| `tools/build.py` | generates `dist/` with fourteen pages (seven per language), `robots.txt`, `sitemap.xml` |
| `tools/nightly.sh WEBROOT` | cron job after a handover: latest release from the repository, then `update-all.sh` |
| `tools/update-all.sh [WEBROOT]` | runs all update scripts, builds, checks and installs. A failing source keeps its old data, a failing build changes nothing |
| `tools/update-preview.sh` | takes a new screenshot for `preview.png`, run by hand, needs Chrome or Chromium |
| `tools/update-*.sh` | the others fetch one kind of figures each; a new one also needs a `step` and a size check in `update-all.sh` |

`dist/` is generated. Never edit it by hand and do not commit it.

```sh
python3 tools/build.py
cd dist && python3 -m http.server 8000
```

Every change to texts, version or figures needs a new build.

## Common tasks

- **Change a text:** always in both language files. In the template, elements with
  `data-i18n="key"` stay empty; the build fills them and aborts if one remains empty.
  Use `{t:key}` in attributes and scripts of the pages.
- **Add a system:** entry in `data/systems.json` (`cat`: `standard`, `brand`, `kind` or
  `service`; for generic terms also `name_en`, for targets that also exist in English `wiki_en`; prefer a wiki category page where one covers the topic well) and a description `sys_<Name>` in both
  language files. Sorting happens during the build.
- **Clickable objects in the living room picture:** `data/room.json`, positions in units of `room.svg`
  (1000 × 680, centre plus width and height, or `quad` for objects drawn in perspective: left x, its top and
  bottom y, right x, its top and bottom y), `systems` takes names from `systems.json`, `links` any other
  address (name, address and, if they differ, the English name and the English address; `#id` for a section of the start page). Title and sentence are `rm_<id>` and `rm_<id>_p` in both language files. If an object moves in
  `room.svg`, move it here too. `{by:name}` in a sentence links a maintainer (name as in MAINTAINER.txt) to
  their modules on the contributors page, used for the DOIF folder on the shelf. The magazine „NEWS“ (`news`) at the left links to announcements, CHANGED and new wiki pages; it only holds fixed links, so it needs no update script. The NAS (`nas`) next to the router stands for database and backup, not for hardware to run FHEM on: that is the small computer (`server`). Both are wired to the router, not to each other. The raised beds on the terrace (`water`) stand for irrigation: the controller sits on its own water pipe in the middle of the left bed, never in the passage, there is no tap. Only the controller is clickable and lights up, not the whole bed. The glass of the right half of the door is the display (`climate`): lightly tinted at the top, fading to clear, with thin glowing lines for temperature, its curve, humidity and solar power. Keep the tint very light, no rim around the lines, and do not add more values. The example tiles deliberately keep their display on the wall; switch and socket hang on the walls, the television (`tv`) at the right edge, the speaker (`audio`) stands on the lowest shelf next to the orange globe lamp, the hanging plant (`plant`) on the rear corner of the sideboard, its vines fall over the edge in different lengths. Plain `<details>`, works without JavaScript. No dots. With a mouse, objects
  light up and show their name on hover only. Touch devices have no hover, there a thin outline always shows what can be tapped
  and the badge with the click hint (`hBadge`) is hidden. Tap areas are at least 28 px, the outline always keeps the size of the object.
  While a card is open the other outlines are hidden, on phones all of them, otherwise they can show through the card.
  Check this with touch emulation (`hover:none`) in portrait too, not just with a narrow window.
  Keep the hover rule inside `@media(hover:hover)`, otherwise phones may need two taps.
  Cards must fit into the picture from 320 px up, in both languages: below 375 px they use smaller type and never get
  higher than the picture. Large objects on the right open their card next to them (class `side`, set by the build).
  The underfloor heating (`heating`) and the light (`light`) have no outline: the loops light up, or the orange globe lamp together with the three light strips of the shelf, the lowest one in coloured sections as an example of a status display, and a soft light around the television in the colours of its picture (`glow` in `room.json`, a fourth value of a line is its colour). The card for light is wider (`wide`), so that it does not cover that strip. Below 768 px its links are smaller, otherwise they do not fit at 320 px.
  The manifold sits low in the left wall: two circuits, supply orange, return blue and turning warm towards the room, its pipes fan out on the floor.
  The corner on the left is the technical one and deliberately symbolic, not realistic: manifold in the left wall, tall open electrical cabinet (`solar`) next to the door with sun and battery module, meter, main switch, breakers, relays and terminals, below it a battery tower of three stacked modules with a control unit on top (`battery`), on castors, without any brand, connected to it.
  Nobody has this equipment in the living room. To show that, the wall behind it turns into a light technical drawing (fine grid, dimension lines, dashed hidden pipes) that runs to the left edge of the picture and fades out towards ceiling, floor and door. Keep it light and without a hard edge, a dark blueprint and a hologram look were tried and dropped.
  The robot vacuum (`vacuum`) has no station, it stands half under the rear end of the sideboard. Do not move it closer to the viewer, very wide windows crop the picture at the bottom.
- **New FHEM version:** only `data/release.json`.
- **Row of figures below „Was ist FHEM?“:** comes from `release.json`, `stats.json` and
  `statistics.json` during the build. In texts, the module count is rounded down to the
  nearest ten.
- **Statistics:** `tools/update-statistics.sh` fetches everything the old statistics page shows, without
  a top list. It drops model names that look like keys or vehicle identification numbers. Keep that filter.
- **Module search:** the list on the statistics page is generated from `modules.json` and
  `summaries.json`. Do not edit descriptions there, they come from the modules themselves.
  The systems on the start page (`systems.json`) remain a selection maintained by hand.
- **Add an application:** put the `.fhem` file into `apps/` unchanged. The format is
  described in the FHEM wiki (AppInstaller_Installationsdateien). The build reads title,
  category, summary, description, tags and modules from its header. Up to 12 files (`APPS_FLAT`) the page
  is a plain list, beyond that it switches to search plus collapsed categories.
  The files themselves are not published: the catalogue the module installs from belongs on fhem.de,
  not on the draft server.
- **Links to single applications:** `{apps:uvindex,flusspegel}` in a text becomes links with the titles from
  these files in `apps/` (used in `mApps` on the start page). The link targets text inside the entry
  (`#app-<file name>`), so the browser opens the entry without JavaScript. On trial, feedback pending.
- **Contributors page:** generated from `contributors.json`, linked in the navigation („Entwickler“; „Community“ was tried, but suggests forum and wiki), in the copyright line of the footer and, with the
  table „Wer betreut was?“, in the FAQ on the start page (`faq6p`). Never edit names there, MAINTAINER.txt is authoritative.
  The links at the top (`.jump`, also on the download page) lead to the sections of the page and reuse their headings; add one for every new section.
  A click on a name filters the table without JavaScript (`#by-<name>`, `:target` rules from the build).
  The section „Betreuer gesucht“ lists the modules marked `orphan` there, without outdated ones and helper files,
  with the person named next to `orphan` highlighted as looking after it for now.
  Below it, a box (`#mitschreiben`, `coDoc…`) asks for co-authors for the beginner's handbook (SVN branch
  `epdf2020`). It is unfinished, so do not link it for beginners yet. Once finished, it belongs on the shelf
  in the living room picture and in „Einstieg“.
- **Picture for shared links:** `preview.png` shows the top of the German start page. If the living room, the
  menu, the headline or the strip below changes, the build prints a warning. Then run
  `tools/update-preview.sh`, look at the picture and commit it together with `tools/preview.sha256`.
- **Page not found:** the web server has to send `404.html` (below `/en/` `en/404.html`) for unknown addresses, in nginx with
  `error_page 404`. It is sent for any address, so the build turns all its links into absolute ones.
- **New subpage:** fragment in `pages/`, plus the entries in `cfg_for`, `jobs` and the
  sitemap in `tools/build.py`, plus title and description in both languages.

## Design

- **Colours** only through the CSS variables in `:root`, always with a light and a dark
  value. Dark mode follows the system setting, there is no switch.
- **Light background:** neutral (`--bg:#f7f8f7`). Cream was compared and dropped.
- **Contrast:** at least 4.5:1 for normal text, 3:1 for large text, light and dark.
- **Living room picture (`room.svg`):** visitors see it as „FHEM-Showroom“ (`hBadge`), since nobody has all of this in the living room. one perspective for everything, the viewer stands slightly left of the middle and looks a little to the
  right. All lines along the window wall run to the same vanishing point, outside too: terrace, driveway, car, lawn
  and hedge stand parallel to the house, only the mountains stay level. Measures: switch 105 cm and socket 30 cm above the floor,
  paving slabs 110 cm, the driveway is six of them deep, the terrace three. The car is drawn to scale: 1.55 m high, its wheels stand at the joint between the first and the second row of slabs in front of the door, so its roof is about level with the horizon and only the front is visible. The post of the wallbox ends behind the chair. Ten small lights along the hedge, no lantern,
  no lights in the driveway. The fig tree and the garage of the lawn mower stand at the far right in front of the hedge. The left blind is half
  down, the right one up. There is no radiator in the room. The air conditioner (`aircon`) hangs on the right wall above the television. Leave enough space between the objects, so that the
  outlines on phones do not overlap. The ceiling has three flat warm white LED panels centred above the table, only their rear ends are in the picture, no pendant lamp. In `room.svg` they are switched off. With the card for light they go on and the room gets brighter: `room-light.svg` lies above the picture (`.art::before`, `mix-blend-mode`, same view box as `room.svg`) and leaves out the view through the door and the television. If door, table, chairs or television move, change it too. There is no sofa, it would hide the manifold and the pipes. The table is rectangular, its long side parallel to the patio door, two chairs on each long side, glass in a wooden frame like the sideboard, the chairs have straight lines. Round shapes were tried and do not match the room. Daylight comes in through the patio door, a little from the left: bright panes on the floor, shadows fall towards the viewer, sides facing the viewer are darker; keep the chairs clear of the front wheel, the box of the wallbox and the socket. Table, chairs, vase, tablet, remote control and sideboard are decoration.
- **Examples below „Was kannst du automatisieren?“:** one small inline SVG each, in the style of the living room
  picture, trigger on the left, reaction on the right, a short sentence below (`m1p` to
  `m3p`). Each tile is an
  example of its own, not a step in a story: no times of day as labels, no text that builds on another
  tile. The pictures reuse parts of the living room: two-part patio door (right half slides), blinds,
  pendant lamp, orange globe lamp, display, radiator and air conditioner. Pendant lamp, wall display and radiator only exist in the tiles, no longer in the living room picture. The garden is the same everywhere: if the raised
  beds, the lawn mower, the terrace, the driveway, the lights along the hedge or the fig tree (`figtree`) change in `room.svg`, change them in all three tiles too.
  The garden camera (`camhead`, in the room `camera`) hangs half hidden behind the left stem of the fig tree and looks towards the driveway. From outside, in
  „Energie & Solar“, it cannot be seen, there a second one (`gatecam`) sits just below the top of the hedge in the corner at the far right, without a post of its own.
  In „Energie & Solar“ the fig tree stands in front, so it has smaller leaves and figs there. „Energie & Solar“ shows the
  beds from outside (`tilebeds`), the windows show what can be seen from inside (`sc-beds`): the left bed, the passage and
  only a short piece of the right one. In the two tiles with a window we look straight at the wall, so the lines outside are level there. Vary the sentences, do not start all three with „Wenn …“.
- **Headings:** every page has exactly one `h1`. On subpages it has the class `h2`, so it looks like the section headings.
- **Keyboard:** the first link of every page (`.skip`) jumps to the content, it only shows when it has the focus.
- **Alignment:** headings, introductions and notes (`.note`) are centred. A short orange line
  (`section>h2::before`) marks every section heading. No small text lines above headings, they only
  repeated the heading or did not match the menu. The one in the hero (`hTag`) is the exception.
- **Menu and headings:** headings do not put the word from the menu in front („Oberflächen: …“ was tried and
  dropped), the underlined menu link already shows where visitors are.
- **Subpage backgrounds:** every subpage opens with a light section (no `tint`), further sections
  alternate between `tint` and light.
- **Breakpoints:** 767.98 / 991.98 / 1199.98 px, like Bootstrap 5.
- **Hero picture:** shows the whole room. On phones and on tablets in portrait mode it is below the text over the full width,
  otherwise next to the text and up to the edge of the window. There the text must not get higher than the picture, or the picture is
  cropped and only a strip of the television is left, which looks cut off. That is why the text is smaller below 1280 px when it stands next to the picture.
  Only very wide windows crop a little at the top and bottom, and phones in landscape at the sides (`--px`).
  A margin with round corners was tried and dropped.
- **Mobile menu** (below 992 px): links centred in two columns, three from 560 px, forum
  button below. The language selection is to the left of the burger. While the menu is open, the burger is a cross.
- **Header on phones** (below 768 px or height up to 480 px): a short script hides it when scrolling down and brings it back when
  scrolling up, but never while the menu or the language selection is open. In landscape it is also slimmer, otherwise it takes up
  a quarter of the screen. Without JavaScript it stays in portrait and scrolls away in landscape.
- **Menu limit:** seven links plus the forum button is the maximum. A new item needs to replace
  or merge with an existing one. „Einstieg“ is not in the menu: it directly follows the hero, and
  the button „Jetzt starten“ leads there. Hardware is not in the menu either, it is linked from the first step in „Was ist FHEM?“ and from the computer in the living room picture.
- **Position in the menu:** the build marks the link of the open page with `aria-current="page"`, shown as a
  plain underline (an orange line was tried and dropped). On the start page a short script marks the section in
  view the same way, sections without a menu item mark nothing. Keep the hover underline inside
  `@media(hover:hover)`, otherwise touch devices keep it after a tap and two links look marked. On trial.
- **Backgrounds:** sections alternate between neutral and green (`.tint`), never two of the
  same in a row.
- **Keep it compact:** long lists as chips or a short line instead of many tiles. Extensive
  content belongs on its own page, not on the start page.

## Content

- Short, concrete and without jargon. No freestanding dashes, use a comma, colon or full
  stop instead.
- **No cloud required:** it must stay clearly visible on the start page that FHEM does not
  need a cloud to run. This is particularly important to Rudolf König. It is currently
  stated in the strip below the hero picture (`band0`), in „Was FHEM besonders macht“
  (`f0`) and in the FAQ (`faq2p`). Stay honest: some services (e.g. Telegram, Alexa) and
  updates need the internet, so do not write „cloudlos“ or „100 % lokal“.
- **Forum first, not private mail:** the FAQ (`faq6p`) asks in a friendly way to use the forum. Do
  not write there that there is no help by email, some authors do offer it. The legal notice keeps
  the clear statement below the contact details (`impNoSup`), as on the old page.
- Keep terms apart: MQTT is a protocol, Zigbee2MQTT and Tasmota are software or firmware,
  Shelly is a manufacturer. In the systems section, the four large cards only show standards
  (Zigbee, Z-Wave, KNX, MQTT). The chip list is grouped by type: standards, manufacturers,
  device types, software and services.
- In German texts write „Smartphone“, not „Handy“. In English „phone“ is fine.
- External links open in a new tab (`target="_blank" rel="noopener"`). Check that the
  address is reachable before adding it.
- No private data in texts, examples or screenshots.
- User interfaces: the web front end (FHEMWEB) ships with FHEM and stands alone at the top.
  Below it, under „Aus der Community“, every interface with a public demo gets
  a small tile with a picture, in alphabetical order (word by word) so that none is favoured: three in a row,
  two below 768 px.
  The picture of every tile opens the live demo, the introduction (`oLead`) says so. Below it only wiki, GitHub or forum.
  All others are listed below as links only, also in alphabetical order. If one gets a public demo, it
  moves up to a tile.
- Do not use CSS `filter` on pictures, Safari may show them blurry when zooming in. Dark mode darkens them with a
  transparent layer (`--dim`, `--dimscene`). The build adds a version to the address of every picture, so that
  browsers do not keep the old one.
- `img/frontend-wide.webp` (2880 × 1080) is the FHEMWEB picture from 768 px up, `img/frontend.webp`
  the one for phones. Change both together.
- Pictures in `img/` (tiles 2100 × 1200, captured at that size and not enlarged, so that they stay sharp when zooming in on a phone) use the light theme with the menu hidden (smartVISU: its design „Ice“, the demo itself opens dark), and only come
  from demos (`fhem.cfg.demo` or the linked live demos), never from a private installation.
- Apps for phones are one line below the tiles (`oApp`), only maintained ones. andFHEM was discontinued by its author in 2022, so do not link it. FhemNative is moving from the store apps to a web app that is installed from the browser, so do not link its old store entry.
- The links below lead to where people can get to know and obtain the interface: wiki page
  or project page (e.g. GitHub). If neither exists, temporarily the forum thread. Do not
  link to single pictures.

## Checks before publishing

1. The build runs without errors, both language files have the same keys.
2. Look at all fourteen pages on phone, tablet and desktop, light and dark: nothing overflows,
   no empty texts, no errors in the console.
3. The same with JavaScript turned off, including the mobile menu by keyboard.
4. Try out changed links and functions.
5. Before every release tag, look at `preview.png`: it has to show the current start page (living room, menu,
   headline), and the build must not print a warning about it. If it is outdated, run `tools/update-preview.sh`.
   After publishing, open the picture on the live site once as well.

## Working together

- Small steps: one topic, one change, one commit. Do not rebuild other things on the side.
- Show larger redesigns as a proposal first, then implement them.
- Publishing, pushing and pull requests only after explicit approval, every time anew.
- Commit messages in German.
- Code comments, messages of the scripts and this file in English.

## When handing over to fhem.de

- Set up `404.html` and `en/404.html` as error pages on the web server.
- Change `HOST` in `tools/build.py` and the addresses in the head of `index.html` to the new
  domain, then rebuild.
- Remove the draft notice (`impDraft`) in the legal notice and the `noindex` in `cfg_for` (legal notice and contributors).
- Have the content reviewed by experts, clarify licence and image rights.
- Decide whether version and statistics should be updated automatically.

## Still open

- The AppInstaller module is not part of FHEM yet. Once it is, remove the notice (`aWarn`) on the
  applications page and check the commands and links there.
- A new hero picture.
