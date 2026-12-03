#!/usr/bin/env python3
"""Build site/art/ from the La Ceibona illustrations.

Reads the transparent PNG cut-outs (named <genus>-<species>.png and
<genus>-<species>-2.png) from two folders in the Home Assistant project:

  1. SRC, the drawings made for La Ceibona (credited to La Ceibona), and
  2. LIBRARY, the AvianVisitors / HABirdDashboard kacho-e library (credited
     to AvianVisitors), only for species the station has heard so far (asked
     of BirdWeather at build time). A La Ceibona drawing wins over a library one.

It writes them as WebP into site/art/artwork/classic/birds/, and writes the
manifest.json, birdnet_aliases.json and ATTRIBUTION.md the page reads.

    python3 tools/build_art.py

Rerun it whenever an illustration is added or retouched. A WebP is only
re-encoded when its PNG is newer; WebPs with no PNG left are removed.
"""
import json
import urllib.request
import os
from concurrent.futures import ProcessPoolExecutor
import re
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent.parent
# The Home Assistant project, next to this repository: ../HomeAssistant/Aves.
AVES = Path(os.environ.get("AVES_DIR") or HERE.parent.parent / "HomeAssistant" / "Aves")
SRC = AVES / "arte" / "illustrations"
LIBRARY = AVES / "habird-upstream" / "avian" / "assets" / "illustrations"
# Renamed-species pairs the HA card uses (BirdNET-Go's aliases.json); read both ways.
TAXON_JS = AVES / "habird-upstream" / "homeassistant" / "www" / "apt.js"
OUT = HERE / "site" / "art"
BIRDS = OUT / "artwork" / "classic" / "birds"
SOURCE = json.loads((HERE / "site" / "source.json").read_text())
STATION = SOURCE["birdweatherStation"]
# Species judged misidentifications: the page hides them, so their library drawings are left out.
HIDDEN = {n.lower() for n in SOURCE.get("hide", [])}
CACHE = HERE / ".art_cache.json"
MAX_SIDE = 1200      # Fugleramme's cut-outs are about this size
QUALITY = 88

# Shown under the illustration on each bird's card; the full text is in Credits.
CREDIT = ("Illustration for La Ceibona generated with AI (Google Gemini 2.5 Flash Image), "
          "in the style of Japanese kachō-e woodblock prints. "
          "Selection and retouching: Guillermo Durán. Public domain (CC0).")

LIBRARY_CREDIT = ("Kachō-e illustration from Teddy Warner's AvianVisitors library and its contributors, "
                  "via HABirdDashboard (MIT).")
# The same lines in Spanish, for the page's Spanish version (manifest "credit_es").
CREDIT_ES = ("Ilustración para La Ceibona generada con IA (Google Gemini 2.5 Flash Image), "
             "al estilo de los grabados japoneses kachō-e. "
             "Selección y retoque: Guillermo Durán. Dominio público (CC0).")
LIBRARY_CREDIT_ES = ("Ilustración kachō-e de la biblioteca AvianVisitors de Teddy Warner y sus colaboradores, "
                     "vía HABirdDashboard (MIT).")

# BirdWeather name -> the name the illustration is filed under.
ALIASES = {
    "Ciccaba virgata": "Strix virgata",   # Mottled Owl
}

ATTRIBUTION = """# La Ceibona bird illustrations

Bird illustrations for La Ceibona generated with AI (Google Gemini 2.5 Flash
Image) using the HABirdDashboard pipeline (https://github.com/adamoberley/HABirdDashboard,
based on Teddy Warner's AvianVisitors, https://github.com/Twarner491/AvianVisitors).
Style after public-domain Japanese kachō-e woodblock prints (Ohara Koson and
others; Rijksmuseum, via Wikimedia Commons); reference photos from Wikipedia.
Species notes, selection and retouching: Guillermo Durán.

Species not drawn for La Ceibona use the kachō-e illustration library of
AvianVisitors by Teddy Warner (https://github.com/Twarner491/AvianVisitors)
and its artwork contributors, as distributed with HABirdDashboard (MIT).

Any remaining cut-outs on the page come from the Fugleramme project
(https://github.com/arnegiacomo/fugleramme), CC BY-SA 4.0, loaded from its
GitHub repository.
"""

def taxon_aliases(have: set) -> dict:
    """Reported name -> filed name, for every pair where only one side is drawn."""
    try:
        js = TAXON_JS.read_text(encoding="utf-8")
    except OSError:
        return {}
    block = re.search(r"TAXON_ALIASES\s*=\s*\{(.*?)\}", js, re.S)
    out = {}
    for a, b in re.findall(r'"([A-Z][a-z]+ [a-z]+)"\s*:\s*"([A-Z][a-z]+ [a-z]+)"', block[1] if block else ""):
        sa, sb = (n.lower().replace(" ", "-") for n in (a, b))
        if sb in have and sa not in have:
            out[a] = b
        elif sa in have and sb not in have:
            out[b] = a
    return out


NAME = re.compile(r"^([a-z]+-[a-z]+)(-\d+)?\.png$")


def encode(job: tuple) -> None:
    src, dst = job
    im = Image.open(src).convert("RGBA")
    im.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
    im.save(dst, "WEBP", quality=QUALITY, method=6, exact=False)


def heard_species() -> list:
    """Scientific names of every species the BirdWeather station has heard."""
    q = ('{ station(id: "%s") { topSpecies(limit: 1000, period: {count: 36500, unit: "day"}) '
         '{ species { scientificName } } } }' % STATION)
    req = urllib.request.Request("https://app.birdweather.com/graphql", json.dumps({"query": q}).encode(),
                                 {"Content-Type": "application/json", "User-Agent": "laceibona-aves-build"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    names = [t["species"]["scientificName"] for t in data["data"]["station"]["topSpecies"]]
    return [n for n in names if n.lower() not in HIDDEN]


def pngs(folder: Path) -> dict:
    return {p.stem: p for p in folder.glob("*.png") if NAME.match(p.name)}


def main() -> None:
    ours = pngs(SRC)
    if not ours:
        sys.exit(f"no <genus>-<species>.png files in {SRC}")
    library = pngs(LIBRARY) if LIBRARY.is_dir() else {}
    have = {NAME.match(s + ".png")[1] for s in {**library, **ours}}
    aliases = {**taxon_aliases(have), **ALIASES}
    heard = heard_species()
    wanted = {(aliases.get(n) or n).lower().replace(" ", "-") for n in heard}
    library = {stem: p for stem, p in library.items() if NAME.match(stem + ".png")[1] in wanted}
    BIRDS.mkdir(parents=True, exist_ok=True)

    jobs = {stem: (p, "library", (LIBRARY_CREDIT, LIBRARY_CREDIT_ES)) for stem, p in library.items()}
    jobs.update({stem: (p, "laceibona", (CREDIT, CREDIT_ES)) for stem, p in ours.items()})

    # CACHE (outside site/) records which PNG, and which version of it, each WebP came from.
    try:
        cache = json.loads(CACHE.read_text())
    except (OSError, ValueError):
        cache = {}
    todo, keys = [], {}
    for stem in sorted(jobs):
        p = jobs[stem][0]
        dst = BIRDS / (stem + ".webp")
        st = p.stat()
        keys[stem] = [str(p), st.st_size, st.st_mtime_ns]
        if not (dst.exists() and cache.get(stem) == keys[stem]):
            todo.append((p, dst))
    with ProcessPoolExecutor(max_workers=os.cpu_count()) as pool:
        for n, _ in enumerate(pool.map(encode, todo, chunksize=4), 1):
            if n % 250 == 0:
                print(f"  {n}/{len(todo)} encoded", flush=True)
    for p, dst in todo:
        cache[dst.stem] = keys[dst.stem]
    encoded = len(todo)

    manifest, size = {}, 0
    for stem in sorted(jobs):
        _, source, credit = jobs[stem]
        dst = BIRDS / (stem + ".webp")
        manifest["birds/" + dst.name] = {"source": source, "url": "", "credit": credit[0], "credit_es": credit[1]}
        size += dst.stat().st_size
    for f in BIRDS.iterdir():                    # drop anything whose PNG is gone
        if f.suffix != ".webp" or f.stem not in jobs:
            f.unlink()
            cache.pop(f.stem, None)
    CACHE.write_text(json.dumps(cache, indent=0) + "\n")

    classic = OUT / "artwork" / "classic"
    (classic / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / "birdnet_aliases.json").write_text(json.dumps(aliases, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / "ATTRIBUTION.md").write_text(ATTRIBUTION, encoding="utf-8")

    species = {NAME.match(s + ".png")[1] for s in jobs}
    own = {NAME.match(s + ".png")[1] for s in ours}
    missing = sorted(n for n in heard if (aliases.get(n) or n).lower().replace(" ", "-") not in species)
    print(f"station has heard {len(heard)} species; not drawn: {', '.join(missing) or 'none'}")
    print(f"{len(jobs)} illustrations, {len(species)} species ({len(own)} drawn for La Ceibona); "
          f"{encoded} encoded; {size / 1e6:.1f} MB WebP in {BIRDS}")


if __name__ == "__main__":
    main()
