# La Ceibona birds website: project notes

A log of what was looked at, decided and done for the La Ceibona bird site.
How to run and update the site is in `README.md`; this file records why it is
the way it is.

**Live site:** https://laceibona-aves.pages.dev
**Preview branch:** https://test.laceibona-aves.pages.dev
**Station:** BirdWeather 32084, "BirdNET-Pi - LaCeibona" (type `birdnetpi`, timezone America/Costa_Rica; the type label is misleading: the station is fed by BirdNET-Go, see "Why some detections never reach the site"), https://app.birdweather.com/stations/32084
**Built on:** Birdsong v0.42 by Ed Stone (MIT), https://github.com/dopeytree/birdsong, upstream commit `c82920c07e1cfd86e987a255ebc639b18d063501`

---

## 1. Feasibility check (2026-11-25)

The question was whether Birdsong, fed from the BirdWeather station, could run
on a free website.

What Birdsong is:
- A single HTML page (`html/index.html`, about 108 KB, no build step) plus the
  IM Fell English fonts.
- It is shipped as a Docker image: nginx serves the page and, when
  `BIRDWEATHER_STATION` is set, forwards `/graphql` to
  `https://app.birdweather.com/graphql` and writes a `source.json` telling the
  page which station to read.
- The page already has a mode for calling BirdWeather directly: with
  `"proxy": false` in `source.json` it uses `https://app.birdweather.com/graphql`
  itself.

What was checked:
- **CORS:** BirdWeather's GraphQL endpoint answers a browser preflight with
  `Access-Control-Allow-Origin: *`, so a page on any domain can call it. No
  proxy, Worker or server is needed.
- **Station:** 32084 is public and answers without a token. At the time it had
  51 species since 2026-11-14 (first detection 2026-11-14 21:37 local).
- **What BirdWeather does not provide** (the card leaves these off; this is
  Birdsong's documented behaviour, not something we changed): spectrograms,
  weather at the time, family and order, local seasonal abundance, surest
  identification, "new to the station" notes. "Calls by hour" only covers the
  last seven days. The card no longer shows "first heard" at all.
- **Not usable directly:** the Raspberry Pi was taken to run BirdNET-Pi (from
  BirdWeather's station type). **Wrong** (corrected 2026-12-06): it runs only
  BirdNET-Go, as a Home Assistant add-on, and BirdNET-Go uploads to BirdWeather.
  Reading through BirdWeather is still the route, because BirdNET-Go's port
  8080 is closed (its settings API exposes the camera hub password).

Conclusion: feasible on any free static host (GitHub Pages, Netlify,
Cloudflare Pages). The real gap was the illustrations.

## 2. Illustration coverage

Birdsong's cut-outs come from Fugleramme (https://github.com/arnegiacomo/fugleramme,
"classic" style, CC BY-SA 4.0): about 1,560 images of about 890 species,
mostly European and North American. Of the station's 51 species, **36 had no
Fugleramme cut-out**, including the busiest (Common Pauraque, Scrub Euphonia,
White-tipped Dove, Tropical Kingbird, Inca Dove, Collared Forest-Falcon,
Clay-colored Thrush) and all the owls, parrots, motmots and trogons.

The user's own illustrations, made in the Home Assistant project, were at
`/media/nvme2tb/analysis/otros/HomeAssistant/Aves/arte/illustrations/`:
- 76 transparent PNGs (RGBA), 38 species, two poses each
  (`<genus>-<species>.png` and `<genus>-<species>-2.png`), already named the
  way Birdsong files them.
- They cover **35 of the 36 missing species** directly.
- The 36th, Mottled Owl, is filed as *Strix virgata*, while BirdWeather reports
  *Ciccaba virgata*. Fixed with an alias (see §4).
- Great Kiskadee has both a Fugleramme cut-out and our own; ours is shown first.
- Spectacled Owl (*Pulsatrix perspicillata*) is drawn but not yet heard at the
  station; it will appear when it is.

Result: every species heard so far is drawn: our art for 37, Fugleramme for
the other 14. No Wikimedia Commons fallbacks or photographs are needed.

### Credit for the illustrations

As given by the user:

> Bird illustrations for La Ceibona generated with AI (Google Gemini 2.5 Flash
> Image) using the HABirdDashboard pipeline (based on Teddy Warner's
> AvianVisitors). Style after public-domain Japanese kachō-e woodblock prints
> (Ohara Koson and others; Rijksmuseum, via Wikimedia Commons); reference
> photos from Wikipedia. Species notes, selection and retouching: Guillermo
> Durán.

This full text is in the page's Settings → Credits panel and in
`site/art/ATTRIBUTION.md`. Each bird's card shows a shorter line:
"Illustration for La Ceibona generated with AI (Google Gemini 2.5 Flash
Image), in the style of Japanese kachō-e woodblock prints. Selection and
retouching: Guillermo Durán."

Fugleramme cut-outs keep their own CC BY-SA 4.0 credit on their cards.

## 3. Hosting decision: same Cloudflare account as the weather station

The weather station (`/media/nvme2tb/analysis/otros/LaCeibona_weatherstation/`,
https://laceibona-weather.pages.dev) uses a Worker (cron every 5 minutes, plus
API reads), KV, and Pages.

The bird site uses **only Pages**, as a separate project, with no Worker and
no KV. Visitors' browsers read BirdWeather directly. So:
- Serving static files on Pages has no request or bandwidth cap on the free
  plan, and does not count against the Worker/KV limits the weather station
  depends on (100k Worker requests a day, KV reads and writes).
- Pages limits that apply: 20,000 files and 25 MiB per file per site. This
  site is 86 files and 5.4 MB.
- Shared between projects: the monthly build allowance. We deploy with
  `wrangler pages deploy` (a direct upload, not a Git build), and only
  redeploy when art changes.

Decision: same account, new project `laceibona-aves`.

## 4. What was built

```
birds_web/
├── README.md             how to run, update and deploy
├── PROJECT_NOTES.md      this file
├── deploy.sh             builds the art, then wrangler pages deploy
├── site/                 everything that is uploaded
│   ├── index.html        Birdsong v0.42, patched
│   ├── source.json       {"birdweatherStation":"32084","proxy":false,"birdnet":false}
│   ├── _headers          Cloudflare caching: source.json no-store, art 7 days, fonts 30 days
│   ├── fonts/            IM Fell English (SIL OFL)
│   └── art/              built by tools/build_art.py; do not edit by hand
│       ├── artwork/classic/manifest.json
│       ├── artwork/classic/birds/*.webp   76 images
│       ├── birdnet_aliases.json           {"Ciccaba virgata": "Strix virgata"}
│       └── ATTRIBUTION.md
├── tools/build_art.py    PNG → WebP (max side 1200 px, quality 88), manifest, aliases, attribution
└── upstream/             untouched Birdsong index.html, LICENSE, COMMIT, and laceibona.patch
```

### Changes to Birdsong's page (`upstream/laceibona.patch`)

1. **Art loader merges sources.** Upstream reads the first `art/` source that
   answers (the local folder, else Fugleramme on GitHub) and stops. A partial
   local folder would therefore hide all of Fugleramme. The patched
   `loadFugleramme()` reads both in parallel and merges them, local first, so
   our drawing leads for any species we have and every other species still
   gets its Fugleramme cut-out. Aliases are merged too (local wins). A manifest
   entry may carry its own `credit` line, used on the card. This avoided
   copying Fugleramme's 286 MB classic set.
2. **Credits panel** gained the La Ceibona illustration credit.
3. **Support panel bird** now uses our Lesson's Motmot. Upstream pointed at a
   local Fugleramme cardinal that only exists inside the Docker image.

### Image conversion

76 PNGs, 27.6 MB → WebP 4.7 MB. The originals stay in the Home Assistant
folder; `build_art.py` rebuilds `site/art/` from them on every deploy.

## 5. Verification

Done with headless Chromium (Playwright), locally and then on Cloudflare:
- **Local, all-time view:** 51 species from 6,488 calls; 38 images from our
  art (37 species plus the Support bird), 14 from Fugleramme; no console
  errors, no failed requests.
- **Mottled Owl card:** shows `strix-virgata.webp` through the alias, with the
  short credit line, and recordings play.
- **Phone width (390 px):** no horizontal scroll.
- **Preview deployment:** same result. The `test.` alias returned an SSL error
  for the first few minutes while Cloudflare issued its certificate; the
  deployment-hash URL worked straight away.
- **Production, default seven-day view:** 37 species from 4,692 calls, 29
  drawn with our art and 8 with Fugleramme; no errors. `source.json` is served
  with `Cache-Control: no-store`.

## 6. Deployment (2026-11-25)

- Wrangler 4.86.0, taken from the weather project
  (`../LaCeibona_weatherstation/fetcher/node_modules/.bin/wrangler`), using the
  existing Cloudflare login.
- `wrangler pages project create laceibona-aves --production-branch main`
- `./deploy.sh test` → https://test.laceibona-aves.pages.dev (deployment `40f8991d`)
- `./deploy.sh main` → https://laceibona-aves.pages.dev (deployment `8d868d7f`)

## 7. Open items and ideas

- **Spanish version:** wanted later; English is fine for now. To do: translate
  the page's interface text; take descriptions from Spanish Wikipedia; Spanish
  species names are available in BirdNET's label list
  (`model/l18n/labels_es.json`, per the HA notes). Choose between a separate
  `/es/` page and a language switch.
- **Heading:** done 2026-12-02 (see §11).
- **New species:** when the station hears a species with no art (ours or
  Fugleramme's), the page falls back to a Wikimedia Commons plate, then
  BirdWeather's photo. Generate an illustration in the HA pipeline, drop the
  PNG in the illustrations folder, and run `./deploy.sh main`. Check names
  against BirdWeather's scientific names and add aliases when they differ.
- **Upstream updates:** Birdsong is actively developed. To take a new version,
  fetch its `html/index.html` into `upstream/`, reapply `laceibona.patch`, test
  locally, then deploy.
- **Wrangler** is several versions behind (4.86.0; 4.168.0 available). It works
  as is; update it in the weather project if a deploy ever fails.

## 8. Art update (2026-11-30): every species drawn, no photos

**First pass:** added 5 new La Ceibona species (10 drawings) from
`arte/illustrations/`: Lineated Woodpecker, Hoffmann's Woodpecker, Nutting's
Flycatcher, Stripe-headed Sparrow, Blue-gray Tanager (deployment `e1a8f32c`).

**The user then saw photos, not drawings.** Causes found:
- The station had heard 64 species; only 43 had our drawings. 18 fell back to
  Fugleramme's engravings (Audubon, Gould...), 1 to an Audubon plate on
  Commons, and 2 (Northern Emerald-Toucanet, Yellow-throated Euphonia) to
  BirdWeather photos.
- `_headers` cached `/art/*`, manifest included, for 7 days, so returning
  visitors did not see newly added drawings.

**Fixes:**
- `build_art.py` also reads the HA kachō-e library
  (`HomeAssistant/Aves/habird-upstream/avian/assets/illustrations/`,
  AvianVisitors by Teddy Warner and contributors, MIT), but **only for species
  the station has heard** (asked of BirdWeather at build time, by the user's
  choice: not the whole 1,300-species library). Our own drawings always win.
  Library drawings carry an AvianVisitors credit line on the card; the Credits
  panel and `ATTRIBUTION.md` mention it too.
- Aliases: the HA card's `TAXON_ALIASES` (in `apt.js`) are read and added to
  `birdnet_aliases.json` where only one name of a pair is drawn.
- The build is incremental (cache in `.art_cache.json`, outside `site/`) and
  parallel; it prints any heard species still without a drawing.
- `_headers`: `manifest.json` and `birdnet_aliases.json` `no-cache`; images
  1 day.
- The two undrawn species were generated with the HA pipeline at the user's
  request (5 Gemini images, about US$0.20; see `HA_AVES.md`, changelog
  2026-11-30) and put in `arte/illustrations/`. Not yet on the HA card.

Result: 64 heard species, all drawn (45 species of our own art, 20 from the
library; Spectacled Owl drawn but not heard); 130 WebPs, 7.8 MB. Playwright on
production, all-time and seven-day views: every bird image from the site's
own `art/`, none from Fugleramme, Commons or BirdWeather; no console errors.
Deployed `test` (`711e6abe`), then `main` (`8b243c61`).

**When a new species is heard:** `./deploy.sh main` picks it up from the
library if it is there; otherwise the build lists it as "not drawn" and it
needs generating in the HA pipeline.

**Follow-up, same day:** the user still saw photos. Their browser held the
old `manifest.json` under the former 7-day header, which the new `_headers`
cannot reach. Reproduced with a local server (old manifest with the 7-day
header, then a normal reload: 24 photos and engravings remained). The page now fetches
`manifest.json` and `birdnet_aliases.json` with `{ cache: "no-cache" }`
(patch updated); the same test then shows only drawings. `index.html` is
served `max-age=0, must-revalidate`, so the fix reaches every visitor on
their next load. Deployed `main` (`8456d7cb`).

## 9. Art update (2026-12-02)

Added 2 new La Ceibona species (4 drawings) from `arte/illustrations/`:
Orange-fronted Parakeet (*Eupsittula canicularis*) and Streak-headed
Woodcreeper (*Lepidocolaptes souleyetii*). The build reported 67 heard species,
none undrawn (47 with our own art); 134 WebPs, 8.1 MB. Checked that the new
images and manifest entries are served on the preview. Deployed `test`
(`94aa570f`), then `main` (`c7054841`).

## 10. Hiding misidentifications (2026-12-02)

The user judged Eastern Bluebird (*Sialia sialis*), a North American bird,
a BirdNET misidentification and asked to hide it on the site only (not to
delete the detections on BirdWeather). Done by species:
- `site/source.json` gained `"hide": ["Sialia sialis"]`.
- The page (patch updated) reads that list and filters it out of the species
  BirdWeather returns, so it is gone from the plate, the lists, the latest-bird
  view and the species and call totals.
- `build_art.py` drops hidden species from the heard list, so their library
  drawings are not built (own art would still be built).

Result: all-time 66 species from 9,377 calls (was 67 / 9,378). Checked in
headless Chromium locally, on the preview (`492b97c6`) and on production
(`39c18960`), all-time and seven-day views: no bluebird, no console errors.

## 11. Heading (2026-12-02)

Birdsong has no setting for the title; it is written in `index.html`. At the
user's request the heading "Birdsong" became "Birds at La Ceibona", with
"Mojón de Esparza, Puntarenas, Costa Rica" beneath it, and a line
"Monitoring bird songs with a Raspberry Pi and BirdNET since 14 November 2026." The
date is the station's first BirdWeather detection, used for the user's
"since ...."; change it in `index.html` if the Pi ran earlier. The browser tab
reads "Birds at La Ceibona". Settings → "title" hides the new line with the
heading. Ed Stone's Birdsong credit stays in the Credits panel. Patch updated.
Screenshots at 1400 px and 390 px (no horizontal scroll), then deployed `test`
(`4a181ca0`) and `main` (`49a5c62b`).

## Phone layout (2026-12-02)

On screens 720 px wide or less, one-screen mode squeezed the plate to fit the
species index under it. With about 50 species the index is one long column, so
the plate shrank to its 140 px floor and the birds were laid out in a thin
horizontal strip (10–116 px wide). Now, on narrow screens only, the plate's
height is set from the number of birds (about 11,000 px² each, at least 1.4×
the width). Once the birds are placed, the plate is trimmed so they fill the
full width, and the page scrolls past it to the index. At 390 px wide with 45
species, the plate is about 1,180 px tall and the birds are 29–339 px wide.
Desktop is unchanged. See `fitPlate()` and `layout()` in `site/index.html`.

## 12. Art update (2026-12-02): Short-tailed Hawk

Added the user's two new drawings of Short-tailed Hawk (*Buteo brachyurus*,
perched and in flight, light morph) from `arte/illustrations/`. The build
reported 67 heard species, none undrawn (48 with our own art); 134 WebPs,
8.1 MB. Checked that the manifest lists both images and they are served on
production. Deployed `test` (`0c7ba3e7`), then `main` (`75878166`).

## 13. Larger small birds on phones (2026-12-02)

On a 390 px phone most birds sat at the size floor (a fifth of the busiest,
by side) and came out 28–55 px wide, against 330+ px for the busiest. On
narrow screens only, the floor is now 0.3 and the plate gets 18,000 px² per
bird instead of 11,000. Raising the floor alone gained little, because the
layout is then shrunk to fit the width, so both changes are needed.
Measured at 390 px, seven-day view, 46 species: smallest 29 → 41 px, median
47 → 65 px, largest 331 → 317 px, plate 1,165 → 1,749 px tall; no horizontal
scroll. Desktop (1400 px) gives the same sizes as before.
Deployed `test` (`33aebcbf`), then `main` (`0e69dc42`). `upstream/laceibona.patch` regenerated. It had not yet included the phone
layout change above.

## 14. No name label on phones (2026-12-02)

On a phone, tapping a bird opens its card. Closing the card put focus back on
the bird, which brought up the hover label (name, Latin name, calls) and a red
outline that stayed until the next tap elsewhere. At 720 px wide or less,
`showTip()` now does nothing, and closing the card takes focus off the bird.
The card itself is unchanged. On desktop the label still shows on hover.
Deployed `test` (`e3e55d2b`), then `main` (`7db5004a`).

## 15. Art update (2026-12-02): White-fronted Amazon

The user replaced both drawings of White-fronted Amazon (*Amazona albifrons*,
perched and in flight) in `arte/illustrations/`. The build re-encoded the two
files (67 heard species, none undrawn). Deployed `test` (`8423179f`), then `main` (`7db5004a`); the
served WebPs match the local build. The file names did not change and the
images are cached for a day, so a returning visitor may see the old drawings
for up to 24 hours.

## 16. Art update (2026-12-02): Orange-chinned Parakeet

The user replaced both drawings of Orange-chinned Parakeet (*Brotogeris
jugularis*) in `arte/illustrations/`. The build re-encoded the two files
(67 heard species, none undrawn, 48 with our own art). Deployed `test`
(`d6e1e625`), then `main` (`508a0d5e`); the served WebPs match the local
build. Returning visitors may see the old drawings for up to 24 hours (cache).

## 17. Illustrations shared (2026-12-03)

The user chose to share our drawings in two places, CC0 for our own repo:

- **https://github.com/GuiAlDuS/laceibona-aves-ilustraciones** (public, CC0
  1.0): the 96 PNGs (48 species), 200 px WebP previews, `especies.csv`
  (scientific, English and Spanish names from BirdNET's label lists; Mottled
  Owl's Spanish name "Cárabo Café" set by hand) and a bilingual README with a
  gallery. Local copy at `../laceibona-aves-ilustraciones`; after new drawings,
  run `python3 tools/actualizar.py` there, then commit and push.
  `arte/illustrations/` in the HA repo stays the working folder.
- **Pull request to HABirdDashboard:**
  https://github.com/adamoberley/HABirdDashboard/pull/114, from the fork
  GuiAlDuS/HABirdDashboard, branch `add-costa-rica-species` (local clone
  `../HABirdDashboard-contrib`). It has the 96 PNGs, species notes for 30,
  rebuilt masks, flight headings (`build_dirs.py` and `--verify` with Gemini,
  about 100 vision calls, approved by the user), the rebuilt card, and
  SKETCH/IMG_VERSION r24. Upstream's tests passed 30/30. Pacific
  Screech-Owl's flight pose was flagged ambiguous (renders upright). Upstream
  art is MIT.

## 18. Fork, no Settings, Spanish by default (2026-12-03)

The user chose to make the site a fork of Birdsong, remove the Settings
panel, and make Spanish the default.

- **Fork:** https://github.com/GuiAlDuS/birdsong (remotes `origin` = fork,
  `upstream` = dopeytree/birdsong). `birds_web/` itself is now the working
  copy: upstream's tree at the root, our files moved into `laceibona/`.
  `laceibona.patch` and `upstream/` are gone: the patch became commit
  "Patch the page for La Ceibona" on `html/index.html` (the patched page was
  byte-identical to the deployed one). Upstream had not moved since
  `c82920c`. A copy of the folder from before is in
  `../birds_web_backup_2026-12-03.tar.gz`.
- **Settings removed:** station, show options, Home Assistant card builder
  and Support are gone; an About panel (Lesson's Motmot, station, full
  credits, links to the CC0 drawings and to the fork) takes the button's
  place. Old stored settings (`birdplate.server`, `station`, `show.*`,
  `limit`, `markAt`, `sizeBy`, `fit`, `parts`) are deleted on load. Plate
  choices made in a bird's card (`choice.*`) and the period are kept.
- **Spanish:** default `es`; `?lang=en|es` for one visit, the switch beside
  About stores `birdplate.lang`. Strings in `STRINGS` (English is upstream's
  wording). Spanish species names from BirdWeather's `translations(locale:"es")`
  (BirdNET's list; all 68 heard species have one; "(grupo …)" is dropped).
  Descriptions from es.wikipedia (first sentence or two, with a leading list
  of other local names cut out), English when there is no Spanish article.
  Dates and numbers in `es-CR`. Card credits from the manifest's `credit_es`.
- Checked with headless Chromium (local build): both languages, the switch
  and its memory, a bird's card, About, 390 px phone width; no script errors.
- Deployed `test` (`59a69d3d`), then `main` (`d7b0149d`) at the user's
  request. Production checked headless in both languages: 44 drawn birds in
  the seven-day view, no errors. The user is redrawing some species and will
  say when to update.

## Tagline wording (2026-12-04)

The line under the heading now reads "Monitoreando los cantos de las aves con
una Raspberry Pi y BirdNET desde el 14 de noviembre de 2026." / "Monitoring
bird songs with a Raspberry Pi and BirdNET since 14 November 2026." Shipped
with the Little Tinamou drawings. Deployed `test` (`6ccef9f2`), then `main`
(`04856a97`); production checked with curl.

## Art update (2026-12-04): Western Wood-Pewee, our own drawing

The library drawing of Western Wood-Pewee (*Contopus sordidulus*, heard
12-04) was wrong for the species (mask, white wing band), so it was redrawn in
the HA pipeline (`HA_AVES.md`, changelog 2026-12-04, card lc31). The build
reported 70 heard species, none undrawn (51 with our own art); the manifest
now gives `source: laceibona` for both pewee images. Deployed `test`
(`d39965c2`), then `main` (`d7eb9a70`); production checked with curl (both
WebPs byte-identical to the build, manifest updated).

## Costa Rican Spanish names (2026-12-04)

The user asked for Costa Rican species names instead of BirdNET's generic
Spanish ones (e.g. Turdus grayi was "Zorzal pardo", now "Mirlo Pardo").
Source: eBird's taxonomy in its `es_CR` locale (public API, no key), which
follows the names used in Costa Rica. `tools/build_names.py` writes
`site/nombres_cr.json` (1766 species, 80 KB, 25 KB gzipped; only species
with a Costa Rican name), with an `OVERRIDES` dict for names chosen by hand
(empty for now). The page loads it in Spanish only; `esName()` looks up the
scientific name, then its BirdNET alias, then falls back to BirdWeather's name.
All 48 drawn species have an es_CR name. Not the colloquial names (yigüirro,
pecho amarillo...); those could go in `OVERRIDES`. Credits updated in both
languages. Deployed `test` (`3e6726b1`), then `main` (`f15b7478`); both
checked with curl. Rerun the script when eBird updates its taxonomy. The CC0
illustrations repo's `especies.csv` still uses BirdNET's names.

## Art update (2026-12-04): Montezuma Oropendola

New own drawings of Montezuma Oropendola (*Psarocolius montezuma*, heard
12-04; HA pipeline card lc32, `HA_AVES.md` changelog 2026-12-04; the detection
may be a misidentification, as it is mainly a Caribbean-slope bird). The build
reported 71 heard species, none undrawn (52 with our own art). Deployed `test`
(`531509ff`), then `main` (`1a573ecf`); production checked with curl (both
WebPs byte-identical to the build, manifest has both entries).

## Names on the species card, popular names, larger hover box (2026-12-05)

The user asked for every name on the detail card, in this order:
- Spanish: *Latin* (main line), official Costa Rican name (eBird es_CR),
  "En inglés: ..." (English name), "Nombre popular: ..." (popular name).
- English: English name, *Latin*, "In Spanish: ..." (official Costa Rican
  name), "Known locally as: ...".
The "latest heard" view shows only the Latin name in Spanish; English is as
before. The popular names (yigüirro, cristofué, yuré...) have no data source, so
they are kept by hand in `site/vernaculos_cr.json` (scientific name -> text,
looked up also through the BirdNET alias). It starts with 13 names Claude was
sure of; the user will review and extend it. `nombres_cr.json` now loads in both
languages and the BirdWeather query always asks for the Spanish translation.

Bug found on `test`: the card's late parts (Wikipedia description, extra
details and recordings, other plates) checked "still the same bird?" by
comparing `#dSci`'s text to the Latin name, which broke once that line held the
Spanish name. They now check `detail.dataset.sci`.

The hover box (`#tip`) now grows with the window (`clamp(1rem, .5vw + .6rem,
1.4rem)`): unchanged on a laptop, about 20% larger at 1920px, 40% at 2560px.

Own drawings of a newly heard Least Bittern (*Ixobrychus exilis*, BirdNET
alias *Botaurus exilis*, PNGs saved 12-05 09:43) went out with this deploy: 72
heard species, 53 with our own art, 19 still on the library's.

Rule from the user (2026-12-05): always use the user's own illustrations
(`HomeAssistant/Aves/arte/illustrations/`). `build_art.py` already prefers them
over the library; the library only covers species not yet drawn.

## Fix: card credit in the wrong language (2026-12-05)

The user saw the cuyeo's Spanish card credit the illustration in English. Cause:
picking another plate on a card stored the plate in the browser
(`choice.<sci>`) with its credit text in the language of that moment, and
`choosePlates()` returned it as stored. Now the stored choice is matched by
`src` against today's plate list, so the credit follows the page's language; a
choice no longer in the list (a library drawing since replaced by our own) is
forgotten. Checked all 71 shown species: every manifest entry has
`credit_es`; every species has a Wikipedia summary in both es and en (so no
Spanish card falls back to an English description); build: none undrawn.

## Own drawings of Squirrel Cuckoo (2026-12-05)

Own drawings of a newly heard Squirrel Cuckoo (*Piaya cayana*, PNGs saved
12-05 18:37) deployed to production (deployment `78312a65`): 73 heard species,
54 with our own art, none undrawn.

## Own drawings of Black-billed Cuckoo (2026-12-06)

Own drawings of a newly heard Black-billed Cuckoo (*Coccyzus erythropthalmus*,
PNGs saved 12-06 08:26) deployed to production (deployment `37c041d1`): 73
heard species, 55 with our own art, none undrawn.

## Red sun for birds heard in the last five minutes; phone heading; index counts (2026-12-06)

- **Why the old "newest" dot never showed:** BirdWeather's `topSpecies` gives
  totals with no times, so every species had `last: ""`. The same GraphQL
  request now also asks for the station's 50 latest `detections`; each species
  among them gets its last-heard time (which also fills "last heard" on the
  card and makes the old dot work).
- **Red sun:** every species heard in the last 5 minutes (`RECENT_MS`) gets a
  soft madder disc behind it (`.bird.recent::before`, bokashi gradient, capped
  at 280 px by `sunSize`). It fades over 5 minutes with a CSS animation started
  at a negative delay equal to the call's age, so it is right whenever the page
  was opened; a new call restarts it. A call that arrives while the page is
  open makes the sun rise once (`.bloom`, off with reduced motion). Several
  species in one minute all glow, each by its own age. `updateRecent()` runs
  after each layout and every 30 s.
- **Line under the periods (`#now`):** "Se oyeron en los últimos cinco
  minutos: …", newest first, each name opening its card; in the heading's
  middle column so it does not move the plate. Recent names are red in the
  index too.
- **Phone:** plate number and links are one running-head line above the title.
- **Index:** a wrapped name keeps its count on its last line (`last baseline`).
- Tested with Playwright by shifting detection times; test `94a1a773`,
  production `7d54aedc`.

## Why some detections never reach the site (investigated 2026-12-06)

Prompted by a Black-billed Cuckoo (*Coccyzus erythropthalmus*, 0.90, 2026-12-06
05:52:50) that BirdNET-Go reported but the site never showed. The site was not
at fault: it shows exactly what BirdWeather station 32084 holds, and the
cuckoo is not there (none at the station, ever; `overrideStationFilters:true`
shows nothing more either).

**Data path:** Cam calle (Reolink) → BirdNET-Go add-on on the HA Pi (BirdNET+
v3 since 2026-11-28) → BirdWeather upload (`realtime.birdweather`: enabled,
threshold 0.7, retries 3, first after 30 s, ×2, max 600 s) → station 32084 →
the site's GraphQL calls. Nothing under 0.7 is uploaded (checked: none was).

**Method:** every BirdNET-Go detection since 2026-11-14 (17,795 rows, read-only
`sqlite3 -readonly` on `/addon_configs/db21ed7f_birdnet-go/birdnet.db`, tables
`detections` + `labels`) matched to BirdWeather's 11,267 station detections
(GraphQL, paged 250 at a time) by species and time (±60 s). BirdWeather names
resolved through `species(scientificName:)`, which maps synonyms
(*Strix virgata* → *Ciccaba virgata*, *Botaurus exilis* → *Ixobrychus exilis*,
*Astur cooperii* → *Accipiter cooperii*). Of 13,378 detections ≥ 0.7, 2,183
never arrived. Two causes:

1. **Internet off 23:00–05:00 at La Ceibona** (stated by the user): about
   1,880 of the losses. Almost nothing arrives in those hours (e.g. 02:00–03:00:
   305 lost, 2 sent); the retries give up after about 3.5 minutes. The night
   birds bear it: Common Pauraque ~1,590 lost, Pacific Screech-Owl 74 lost /
   14 sent, Spectacled Owl 30 / 3, also Mottled Owl and Ferruginous Pygmy-Owl.
2. **BirdWeather refuses some species.** In daytime under v3, 47 species
   arrive every time, but these never do: Rufous-backed Wren (*Campylorhynchus
   capistratus*, 221), Northern Tropical Pewee (*Contopus bogotensis*, 5),
   Cooper's Hawk (*Astur cooperii*, 1, 11-30 06:36), Black-billed Cuckoo (1).
   The connection was working: around the cuckoo, uploads at 05:50:14 and
   05:57:34 arrived.
   - The wren and the pewee have **zero detections from any BirdWeather station
     in the world** (5 weeks checked), though BirdWeather knows both species
     (ids 4465, 19736). Both are recent splits that v3 has and BirdNET 2.4
     lacks (2.4: Rufous-naped Wren, Tropical Pewee). BirdNET-Go labels every
     upload `algorithm: "2p4"` (`birdnetAlgorithmVersion` in
     `internal/birdweather/birdweather_client.go`, version 20261122, commit
     `bda6ce2`), so BirdWeather likely checks against 2.4's species.
   - The cuckoo and Cooper's Hawk are accepted from other stations (cuckoo:
     Colombia, probability ~0.005–0.01), and their v3 labels match 2.4's
     (`Coccyzus erythropthalmus_Black-billed Cuckoo`). Likely cause, **not
     proven**: BirdWeather's own place/season check. Its BIRDWEATHER
     probability model gives the cuckoo ~0.0014 and Cooper's Hawk ~0.0095 at
     9.75 N, 84.75 W in weeks 47–48 (`species{probabilities(model:BIRDWEATHER,
     ne:, sw:){locations{coords{lat lon} probabilities}}}`). Yet the station
     stores a Northern Beardless Tyrannulet at 0.03, and other stations have
     detections at 0.0015, so no simple cutoff could be shown.
   - BirdNET-Go hides the refusals: when BirdWeather answers "not found",
     `BirdWeatherAction.Execute` (`internal/analysis/processor/actions_integrations.go`)
     returns without retrying and logs "BirdWeather upload skipped: species not
     recognized" at **debug** level only.

**Consequences for the site:** Rufous-backed Wren, a common bird here, can
never appear; night birds are undercounted; rare visitors (the cuckoo) may be
missing.

**Not checked, and how to check:** BirdNET-Go's own logs. Docker logs can't be
read through the SSH add-on (protection mode), and the `diagnostics/journal.jsonl`
only records boots. The user can run in the HA web terminal
`ha apps logs db21ed7f_birdnet-go | grep -i birdweather` (older HA: `ha addons
logs`): an error at 05:52 would mean a failed upload, silence the debug-level
refusal. For certainty, turn on `realtime.birdweather.debug` /
`logging.modules.birdweather`; any wren detection would show the refusal
within a day.

**Possible fixes (none done):**
- Nights: keep the internet on, or raise BirdNET-Go's retries to outlast six
  hours. Caution: each queued upload keeps its audio in memory, and a night's
  backlog could take hundreds of MB on the Pi.
- Refused species: report to BirdNET-Go (uploads always say "2p4") and
  BirdWeather. On our side, the site could also read a daily species summary
  published from BirdNET-Go as a static file (no Worker, no KV), which would
  bring in the wren, the cuckoo and the night birds.

Working files for this check (temporary): `/tmp/claude-1000/s/849057905251/scratchpad/`
(`alldet.csv`, `bw_hist.json`, `bng.json`, `bw.py`).

## Own drawings of Barred Antshrike, Baird's Sandpiper; Barn Owl redraw (2026-12-07)

Own drawings of Barred Antshrike (*Thamnophilus doliatus*, PNGs saved 12-07
16:30) and Baird's Sandpiper (*Calidris bairdii*, 12-07 08:03), and an own
second Barn Owl plate (`tyto-alba-2`, 12-07 08:26) replacing the library one.
BirdNET's *Tyto furcata* now maps to *Tyto alba* (`birdnet_aliases.json`).
Build: 74 heard species, 58 with our own art, none undrawn. Test deployment
`68f3e86b`, production `aa240dde`.

## Own drawing of Tropical Screech-Owl (2026-12-09)

Own drawings of Tropical Screech-Owl (*Megascops choliba*, PNGs saved 12-09
07:15). The station has not heard it yet, so it is ready for when it does
and is not on the plate yet. Build: 74 heard species, none undrawn; 59
species with our own art.

## Own drawing of Turquoise-browed Motmot (2026-12-12)

Own drawings of Turquoise-browed Motmot (*Eumomota superciliosa*, perched and
in flight, PNGs saved 12-12 13:17). The station has heard it, so it goes on
the plate with our own art. Build: 75 heard species, none undrawn; 60 species
with our own art.

## Own drawing of Vermilion Flycatcher (2026-12-12)

Own drawings of Vermilion Flycatcher (*Pyrocephalus rubinus*, two poses, PNGs
saved 12-12 17:48). The station has heard it, so it goes on the plate with our
own art. Build: 76 heard species, none undrawn; 61 species with our own art.
Production deployment `0e0c49fe`.

## Own drawing of Caspian Tern (2026-12-14)

Own drawings of Caspian Tern (*Hydroprogne caspia*, perched and in flight, PNGs
saved 12-14 05:51). The station has heard it, so it goes on the plate with our
own art. Build: 77 heard species, none undrawn; 62 species with our own art.
Production deployment `e2d3a7d4`.

## Own drawing of White-necked Puffbird (2026-12-15)

Own drawings of White-necked Puffbird (*Notharchus hyperrhynchus*, perched and
in flight, PNGs saved 12-15 06:10). The station has heard it, so it goes on the
plate with our own art. Build: 78 heard species, none undrawn; 63 species with
our own art.

## Redrawn Laughing Falcon (2026-12-15)

Both poses of Laughing Falcon / guaco (*Herpetotheres cachinnans*, perched and
in flight) were redrawn (PNGs saved 12-15 06:21) and replace the 12-03 drawings.

## Own drawing of White-browed Gnatcatcher (2026-12-15)

Own drawings of White-browed Gnatcatcher (*Polioptila bilineata*, two poses,
PNGs saved 12-15 07:55). The station has now heard it, so it goes on the plate
with our own art. Build: 79 heard species, none undrawn; 64 species with our
own art.

## Own drawing of Broad-billed Motmot (2026-12-17)

Own drawings of Broad-billed Motmot / momoto picoancho (*Electron
platyrhynchum*, two poses, PNGs saved 12-17 05:51). The same build picked up
Common Yellowthroat (*Geothlypis trichas*), newly heard, with library art.
Build: 82 heard species, 65 species with our own art; not drawn: Common
Potoo (*Nyctibius griseus*), no drawing anywhere yet.

## Own drawing of Common Potoo (2026-12-17)

Common Potoo / nictibio común, popularly pájaro estaca or pájaro palo (*Nyctibius griseus*), the last heard species
with no drawing, generated with the HA pipeline at the user's request
(`pregen.py`, note in `species-notes.json`; five images and one edit, about
US$0.25). Perched: round 2 kept (side view on a snag, yellow eye; the
breast spots are drop-shaped rather than mottled, feet show). Flight: round 3,
retouched with `retocar_arte.py` to remove a foot and a black throat patch
(the retouch also smoothed the body plumage). Preview
`HomeAssistant/Aves/arte/nictibio_comun_v2.png`. Build: 82 heard species, none
undrawn; 66 species with our own art.

## Own drawing of Green Ibis (2026-12-19)

Green Ibis / ibis verde (*Mesembrinibis cayennensis*, two poses, PNGs saved
12-19), first heard at 02:48 the same night, drawn with the HA pipeline at the
user's request (four images and one blank edit, about US$0.20; details and
flaws in `HomeAssistant/Aves/HA_AVES.md`, 2026-12-19). Perched: round 1,
retouched to a dull grey face and smooth nape; lighter olive than the real
bird. Flight: round 2 with the trailing leg and foot painted out by hand. Preview
`HomeAssistant/Aves/arte/ibis_verde_v1.png`. Build: 83 heard species, none
undrawn; 67 species with our own art. Deployed `test` (`ad62a448`, checked in
headless Firefox: on the plate, "Ibis Verde" in the index), then `main`
(`33e7af68`); the served WebP matches the local build. CC0 repo updated.

## Own drawings of Rufous-collared Sparrow and Rufous Nightjar (2026-12-19, evening)

Rufous-collared Sparrow / chingolo (*Zonotrichia capensis*) and Rufous
Nightjar / chotacabras rojizo (*Antrostomus rufus*), two poses each, drawn with
the HA pipeline at the user's request after BirdNET-Go on the HA Pi heard them
(six images and one edit, about US$0.28; details and flaws in
`HomeAssistant/Aves/HA_AVES.md`, 2026-12-19 evening). Previews
`HomeAssistant/Aves/arte/chingolo_v2.png`, `HomeAssistant/Aves/arte/chotacabras_rojizo_v2.png`.
Build: 84 heard species, none undrawn; 69 species with our own art. Deployed
`test` (`44d3e5a1`), then `main` (`746f75f5`; the first try stopped on a DNS
failure fetching BirdWeather, nothing uploaded); the served WebPs match the
local build. CC0 repo: commit `2128521`.

## Own drawing of Melodious Blackbird (2026-12-22)

Melodious Blackbird / tordo cantor (*Dives dives*), two poses, drawn with the HA
pipeline at the user's request after BirdNET-Go on the HA Pi heard it (four
images and two edits, about US$0.24; details and flaws in
`HomeAssistant/Aves/HA_AVES.md`, 2026-12-22). Preview
`HomeAssistant/Aves/arte/sargento_v2.png`. Build: 85 heard species, none
undrawn; 70 species with our own art. Deployed `test` (`6e01071b`, checked in
headless Firefox: perched on the Siete días plate, "Tordo Cantor" in the index),
then `main` (`45b60449`); the served WebPs match the local build (the first
check straight after the deploy differed, a few seconds later both matched).
CC0 repo updated.

## Baltimore Oriole added from the library (2026-12-25)

Baltimore Oriole / bolsero norteño (*Icterus galbula*), first heard 2026-12-25
06:53 (one detection, 0.81, v3). No new drawing: the AvianVisitors library has
a correct one (black hood, orange body; feet show, tail a bit long), and
`build_art.py` only takes library art for species already heard, so a rebuild
was all it needed. Build: 86 heard species, none undrawn. Deployed `test`
(`730bbc12`, checked in headless Firefox: on the Siete días plate, "Bolsero
Norteño" in the index), then `main` (`924f41f5`); the served WebPs match the
local build.
