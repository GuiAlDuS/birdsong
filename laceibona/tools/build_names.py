#!/usr/bin/env python3
"""Costa Rican Spanish bird names for the page: writes laceibona/site/nombres_cr.json.

Source: eBird's taxonomy in its Costa Rica Spanish locale (es_CR), which
follows the names used in Costa Rica (the Asociación Ornitológica de Costa
Rica's list). Only species that have a Costa Rican name are kept (eBird gives
the English name for the rest). OVERRIDES, below, wins over eBird.

The page uses these names first and falls back to BirdWeather's Spanish name
(BirdNET's list). Run by hand when eBird updates its taxonomy (yearly), then
commit the JSON:  python3 laceibona/tools/build_names.py
"""
import csv
import io
import json
import pathlib
import urllib.request

URL = "https://api.ebird.org/v2/ref/taxonomy/ebird?fmt=csv&cat=species&locale="
OUT = pathlib.Path(__file__).resolve().parent.parent / "site" / "nombres_cr.json"

# Scientific name -> Spanish name, for names chosen by hand.
OVERRIDES = {}


def names(locale):
    req = urllib.request.Request(URL + locale, headers={"User-Agent": "laceibona-aves"})
    with urllib.request.urlopen(req, timeout=60) as r:
        rows = csv.DictReader(io.StringIO(r.read().decode("utf-8")))
        return {row["SCIENTIFIC_NAME"]: row["COMMON_NAME"] for row in rows}


def main():
    en, cr = names("en"), names("es_CR")
    out = {sci: n for sci, n in cr.items() if n and n != en.get(sci)}
    out.update(OVERRIDES)
    OUT.write_text(json.dumps(dict(sorted(out.items())), ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    print(f"{len(out)} names -> {OUT}")


if __name__ == "__main__":
    main()
