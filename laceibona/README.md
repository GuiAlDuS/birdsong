# La Ceibona — Birdsong

The birds heard at La Ceibona's BirdNET-Pi, drawn as one plate, from the
public BirdWeather station [32084](https://app.birdweather.com/stations/32084):
<https://laceibona-aves.pages.dev>. In Spanish by default, with an English
switch.

This repository is a fork of [Birdsong](https://github.com/dopeytree/birdsong)
by Ed Stone (MIT). The page is upstream's `html/index.html`, changed in place
by our commits; everything else the site adds lives in this `laceibona/`
folder. It is hosted as a static site on Cloudflare Pages, in the same account
as the weather station (`../LaCeibona_weatherstation`).

## How it works

- No server, no Worker, no KV. The browser reads detections straight from
  BirdWeather's public GraphQL API, which allows requests from any origin.
- `site/source.json` names the station and tells the page to call BirdWeather
  directly (`"proxy": false`), standing in for the file the Docker image writes.
- `site/art/` holds the drawings: the La Ceibona illustrations, plus the HA
  kachō-e library's drawings for every other species the station has heard
  (the build asks BirdWeather which). The page reads them first, then
  Fugleramme's cut-outs from GitHub for anything else.
- `deploy.sh` assembles the site in `dist/` (not committed): `html/index.html`
  and `html/fonts/` from the root, plus everything in `site/`.

## Files

| Path | What it is |
|---|---|
| `../html/index.html` | the page: Birdsong v0.42 with our changes (below) |
| `site/source.json` | the station, and species to hide |
| `site/_headers` | Cloudflare Pages caching rules |
| `site/art/` | built by `tools/build_art.py`; do not edit by hand |
| `tools/build_art.py` | PNG illustrations → WebP, `manifest.json` (English and Spanish credit), aliases, attribution |
| `tools/build_names.py` | Costa Rican Spanish names from eBird (`es_CR`) → `site/nombres_cr.json`; run by hand, commit the JSON |
| `deploy.sh` | builds the art, assembles `dist/`, deploys to Pages |
| `PROJECT_NOTES.md` | what was decided and why |

## Changes to Birdsong

See `git log upstream/main..main`. In short:

1. The art loader merges the local `art/` folder with Fugleramme instead of
   stopping at the first one found. Local art comes first, and a manifest
   entry may carry its own `credit` (and `credit_es`).
2. The heading reads "Aves de La Ceibona" / "Birds at La Ceibona", with the
   place and a "since" line, in place of "Birdsong".
3. Species listed in `source.json` `"hide"` are left out (see below).
4. No Settings panel: an About panel holds the station and the credits.
   Settings stored by visits before the change are cleared.
5. Spanish by default, English on the switch beside About or with `?lang=en`
   (`?lang=es` forces Spanish). Spanish species names are the Costa Rican
   ones from eBird's `es_CR` locale (`site/nombres_cr.json`, built by
   `tools/build_names.py`), falling back to BirdWeather's (BirdNET's list);
   descriptions from Spanish Wikipedia, falling back to
   English. The strings are in `STRINGS` near the top of the page's script.

## Taking a new Birdsong version

    git fetch upstream
    git merge upstream/main

Fix any conflicts in `html/index.html` (ours are marked "La Ceibona" in the
comments; new upstream text needs adding to `STRINGS` in both languages), try
it with `laceibona/deploy.sh local`, then deploy.

## Adding an illustration

Put `<genus>-<species>.png` (and optionally `-2.png`), with a transparent
background, in `../HomeAssistant/Aves/arte/illustrations/` (next to this
repository; set `AVES_DIR` to use another `Aves` folder), then run
`laceibona/deploy.sh`. The build prints any heard species that still has no
drawing. The file name must match the scientific name BirdWeather uses; when
the names differ, add the pair to `ALIASES` in `tools/build_art.py` (the
Mottled Owl is filed as *Strix virgata*, BirdWeather says *Ciccaba virgata*).
Commit the rebuilt `site/art/`. The drawings are also published, CC0, at
<https://github.com/GuiAlDuS/laceibona-aves-ilustraciones>.

## Hiding a misidentified species

Add its scientific name, as BirdWeather spells it, to `"hide"` in
`site/source.json` (e.g. `"hide": ["Sialia sialis"]`) and run
`laceibona/deploy.sh main`. The page drops it from the plate, lists and totals,
and the build leaves out its library drawing. BirdWeather's data is untouched;
remove the name to bring the species back.

## Deploy

From the repository root, `laceibona/deploy.sh` for a preview URL
(`https://test.laceibona-aves.pages.dev`), `laceibona/deploy.sh main` for
production (`https://laceibona-aves.pages.dev`), `laceibona/deploy.sh local`
to assemble `laceibona/dist/` only, then
`python3 -m http.server -d laceibona/dist 8080`.

First time only, create the Pages project:

    ../LaCeibona_weatherstation/fetcher/node_modules/.bin/wrangler pages project create laceibona-aves --production-branch main

## Credits

Detections from BirdWeather. Bird illustrations for La Ceibona generated with
AI (Google Gemini 2.5 Flash Image) using the HABirdDashboard pipeline (based on
Teddy Warner's AvianVisitors). Style after public-domain Japanese kachō-e
woodblock prints (Ohara Koson and others; Rijksmuseum, via Wikimedia Commons);
reference photos from Wikipedia. Species notes, selection and retouching:
Guillermo Durán. Other drawings: AvianVisitors library (MIT); Fugleramme by
Arne Giacomo, CC BY-SA 4.0. Descriptions from Wikipedia, CC BY-SA. Spanish
names: Costa Rican names from eBird (es_CR); others from BirdNET, via BirdWeather. Typeface IM Fell English, SIL OFL.
