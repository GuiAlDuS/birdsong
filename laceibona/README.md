# La Ceibona — Birdsong

The birds heard at La Ceibona's BirdNET-Pi, drawn as one plate, from the
public BirdWeather station [32084](https://app.birdweather.com/stations/32084).
Built on [Birdsong](https://github.com/dopeytree/birdsong) by Ed Stone (MIT),
hosted as a static site on Cloudflare Pages, in the same account as the
weather station (`../LaCeibona_weatherstation`).

## How it works

- `site/` is the whole site: no server, no Worker, no KV. The browser reads
  detections straight from BirdWeather's public GraphQL API, which allows
  requests from any origin.
- `site/source.json` names the station and tells the page to call BirdWeather
  directly (`"proxy": false`), standing in for the file the Docker image writes.
- `site/art/` holds the drawings: the La Ceibona illustrations, plus the HA
  kachō-e library's drawings for every other species the station has heard
  (the build asks BirdWeather which). The page reads them first, then
  Fugleramme's cut-outs from GitHub for anything else.

## Files

| Path | What it is |
|---|---|
| `site/index.html` | Birdsong v0.42, patched (see below) |
| `site/art/` | built by `tools/build_art.py`; do not edit by hand |
| `site/_headers` | Cloudflare Pages caching rules |
| `tools/build_art.py` | PNG illustrations → WebP, `manifest.json`, aliases, attribution |
| `upstream/` | the untouched Birdsong `index.html`, its commit and licence, and `laceibona.patch` |
| `deploy.sh` | builds the art and deploys to Pages |

## Changes to Birdsong (`upstream/laceibona.patch`)

1. The art loader merges the local `art/` folder with Fugleramme instead of
   stopping at the first one found. Local art comes first, and a manifest
   entry may carry its own `credit`.
2. The Credits panel adds the La Ceibona illustration credit.
3. The Support panel's bird is one of ours (the Docker image's local cardinal
   isn't here).
4. The heading reads "Birds at La Ceibona", with the place and a
   "Monitoring birds…since" line, in place of "Birdsong".
5. Species listed in `source.json` `"hide"` are left out (see below).

To take a new Birdsong version: fetch its `html/index.html` into `upstream/`,
apply `laceibona.patch` (`patch -o site/index.html upstream/index.html upstream/laceibona.patch`),
and fix by hand anything that no longer applies.

## Adding an illustration

Put `<genus>-<species>.png` (and optionally `-2.png`), with a transparent background, in
`/media/nvme2tb/analysis/otros/HomeAssistant/Aves/arte/illustrations/`, then
run `./deploy.sh`. The build prints any heard species that still has no
drawing. The file name must match the scientific name BirdWeather
uses; when the names differ, add the pair to `ALIASES` in `tools/build_art.py`
(the Mottled Owl is filed as *Strix virgata*, BirdWeather says *Ciccaba virgata*).

## Hiding a misidentified species

Add its scientific name, as BirdWeather spells it, to `"hide"` in
`site/source.json` (e.g. `"hide": ["Sialia sialis"]`) and run `./deploy.sh main`.
The page drops it from the plate, lists and totals, and the build leaves out
its library drawing. BirdWeather's data is untouched; remove the name to bring
the species back.

## Deploy

First time only, create the Pages project:

    ../LaCeibona_weatherstation/fetcher/node_modules/.bin/wrangler pages project create laceibona-aves --production-branch main

Then `./deploy.sh` for a preview URL, `./deploy.sh main` for production
(`https://laceibona-aves.pages.dev`).

Try it locally with `python3 -m http.server -d site 8080`.

## Credits

Detections from BirdWeather. Bird illustrations for La Ceibona generated with
AI (Google Gemini 2.5 Flash Image) using the HABirdDashboard pipeline (based on
Teddy Warner's AvianVisitors). Style after public-domain Japanese kachō-e
woodblock prints (Ohara Koson and others; Rijksmuseum, via Wikimedia Commons);
reference photos from Wikipedia. Species notes, selection and retouching:
Guillermo Durán. Other cut-outs: Fugleramme by Arne Giacomo, CC BY-SA 4.0.
Descriptions from Wikipedia, CC BY-SA. Typeface IM Fell English, SIL OFL.
