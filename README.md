# Art on Foot

A free guide to walking between exhibitions in London, by Gökçen Ataman Tanyer.

Website: artonfoot.com

- `shows.json`: the exhibitions
- `checked.json`: the date the listings were last checked

Map: OpenFreeMap, OpenMapTiles, OpenStreetMap. Built with Leaflet and MapLibre GL JS.

After changing `shows.json`, run `python3 tools/pages.py` to rebuild the pages in `exhibitions/`, the sitemap and the area links.

The weekly update: edit the full list, then run `python3 tools/from_master.py <full list> <YYYY-MM-DD>`. It checks the data, writes `shows.json` and `checked.json`, and rebuilds the pages. `tools/venues-to-check.md` is the list of places to add next.
