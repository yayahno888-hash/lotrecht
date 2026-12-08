# LOTRECHT Bau · Website (Konzeptprojekt)

Statische Website einer fiktiven Baufirma aus Bremen. Einziges Projekt ist die Villa Poing, gezeigt mit echten Fotos
(kein Rendering): Startseite, Projektseite mit Flug durch das Haus, Anfrageformular, Impressum, Datenschutz und 404.
Alle Firmen-, Personen- und Projektangaben sind erfunden.

## Lokal ansehen

```sh
py -3.12 -m http.server 8766
# → http://localhost:8766/
```

Kein Build-Schritt nötig. GSAP, ScrollTrigger und Lenis liegen lokal in `js/vendor/`.

## Aufbau

| Ordner / Datei | Inhalt |
|---|---|
| `index.html` | Startseite (Schriftzug hinter dem Haus, Projekt Poing, Räume, Leistungen, Ablauf, Fragen, Anfrage) |
| `poing.html` | Projektseite Villa Poing (Flug ins Haus, Räume, Analyse / Leitidee / Raumfunktion) |
| `impressum.html`, `datenschutz.html`, `404.html` | Unterseiten |
| `css/villa.css` | gemeinsame Basis: Schrift, Kopf, Knöpfe, Hero, Projektseite |
| `css/lot.css` | Startseite und Unterseiten |
| `js/lot.js` | Startseite: Laden, Hero, Laufband, Projekt, Räume, Ablauf |
| `js/villa.js` | Projektseite: Laden, Intro, Flug, Räume, schräge Flächen |
| `js/contact.js` | Anfrageformular |
| `img/villa/` | Fotos der Villa (WebP, 1100 / 2000 px), Hero mit Himmel und Hausfreisteller |
| `tools/villa_assets.py` | erzeugt `img/villa/` aus `_material/haus_fotos/` |

## Kontaktformular anschließen (Formspree)

1. Bei [formspree.io](https://formspree.io) ein Formular anlegen und die Endpunkt-URL kopieren
   (Form `https://formspree.io/f/xxxxxxx`).
2. In `js/contact.js` ganz oben eintragen:

   ```js
   export const FORM_ENDPOINT = 'https://formspree.io/f/xxxxxxx';
   ```

3. `sh tools/bump.sh` ausführen (neue Cache-Version), dann neu deployen.

Solange `FORM_ENDPOINT` leer ist, wird das Senden nur simuliert (1,1 s Ladezustand, dann Erfolgsmeldung).
Die Anfrage geht als JSON-POST raus, der Termin-Dialog nutzt denselben Endpunkt.

## Deploy

Ausgeliefert wird nur `dist/` (ohne `_render/`, `_alt/`, `blender/` und Quelldateien):

```sh
sh tools/dist.sh      # baut dist/ (~25 MB, davon die Bildfolgen den Großteil)
```

**Netlify** (`netlify.toml` ist vorbereitet: Build-Befehl, 404-Seite, Cache- und Sicherheits-Header):

```sh
npm i -g netlify-cli
netlify login
netlify init          # Seite anlegen
netlify deploy        # Vorschau-URL prüfen
netlify deploy --prod
```

**Vercel** (`vercel.json` ist vorbereitet):

```sh
npm i -g vercel
vercel                # Vorschau
vercel --prod
```

Gzip/Brotli machen beide Anbieter automatisch. Die 404-Seite liefert Netlify über die Regel in
`netlify.toml`, Vercel automatisch über `404.html`.

Vor dem echten Deploy: Domain in `index.html` (canonical, `og:url`, `og:image`, JSON-LD), `sitemap.xml`
und `robots.txt` anpassen. Aktuell steht dort der Platzhalter `https://lotrecht-bau.de/`.

## Nach Änderungen

- CSS/JS/Bilder geändert → `sh tools/bump.sh` (setzt `?v=` in allen Seiten und Modulen neu).
- Neue Bildfolge aus Blender → `py -3.12 tools/pngseq.py <png-ordner> <name> [breite_d breite_m]`,
  das schreibt auch `manifest.json` mit neuer Version.
- Projektbilder → `py -3.12 tools/projimg.py <png> <name> <w:h> [fx] [fy]`.
- Firmenbeschriftung der Technik → `py -3.12 tools/decals.py` (schreibt `blender/tex/*.png`).
- Intro-Film → `py -3.12 tools/introvid.py <png-ordner>` (Ausschnitt 16:9 und 9:16, WebM + MP4, Standbild).
- Link-Vorschau → `py -3.12 tools/ogimage.py [render.png]` (1200 × 630, `img/og-image.jpg`).
- Portfolio-Bilder → `py -3.12 tools/portfolio.py` (6 × 1080 × 1350 in `_portfolio/`, Handy-Screenshot
  vorher als `_portfolio/_phone.png` ablegen, 1125 × 2436).
- Technik-Freisteller → `py -3.12 tools/eqconv.py <png-ordner>` (weiche Schattenränder, 1400 px WebP).

## Barrierefreiheit und Leistung

- `prefers-reduced-motion`: kein Intro-Film (nur Standbild), keine Bildfolgen-Animation, Endzustände sichtbar.
- Tastatur: Skip-Link, sichtbarer Fokus, Fokusfalle und Esc in allen Dialogen.
- Erste Ladung ohne Interaktion: Hero lädt nur jedes 4. Bild, der Rest nach der ersten Geste;
  andere Folgen erst, wenn sie zwei Bildschirmhöhen entfernt sind.
