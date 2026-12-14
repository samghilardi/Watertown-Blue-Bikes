# Blue Bikes in Watertown, MA

An interactive look at Blue Bikes (Bluebikes) trips that start or end at a Watertown, Massachusetts station, from the first Watertown trips in July 2020 to the latest monthly file.

A trip counts if it starts **or** ends at a Watertown station. The page also shows what share of those trips start **and** end in town.

## What you can explore

- **Headline numbers:** the share of trips that stay in Watertown, total trips, change from the same months a year earlier, median trip length, e-bike share, and stations in service.
- **Where the trips run:** a map of Watertown and the stations it trades trips with. Filter to trips that start in Watertown, end there, or both. Hover a station for its municipality, dock count and trip counts.
- **Trips by month or year:** stacked columns split by whether trips stay in town, by members and casual riders, or both.
- **When people ride:** share of trips by hour of day, weekdays and weekends.
- **Where trips go:** the other end of each trip, by municipality.
- **Top 10 destinations and starts:** with an option to leave Watertown stations out.
- **Station by station:** every Watertown station's starts, ends and docks. Stations no longer in service are greyed out and in italics.
- **Network growth:** active Watertown stations over time, dropping when a station is removed.

A **Period** menu at the top limits every section to all months, a single year, or a single month. A **Group time series by** switch changes the time-based charts and tables between months and years.

## Run it

The site is plain HTML, CSS and JavaScript with no build step. Because the page loads `data.json`, open it through a web server rather than by double-clicking the file:

```
python3 -m http.server 8000
```

Then visit <http://localhost:8000>. The map background loads from a tile server, so an internet connection is needed for that part.

Any static host works, including GitHub Pages, Cloudflare Pages and Netlify. Serve `index.html`, `data.json` and the `leaflet/` folder together.

## Update the data

`data.json` is generated from the public monthly trip files.

1. Download the monthly files from the [Bluebikes system data](https://s3.amazonaws.com/hubway-data/index.html) page. Most are `.zip`; some months are a plain `.csv`. Put the unzipped `.csv` files in one folder.
2. Run:

   ```
   python3 tools/process_trips.py <folder with csv files> tools/stations.csv data.json
   ```

   This needs only Python 3 and takes a few minutes.
3. Replace `data.json` on your site.

### How trips are matched to Watertown

- Files from April 2023 on mark Watertown stations with IDs starting with `W`. Older files use numeric IDs, which the script matches by station position.
- The other end of each trip is labelled with a municipality by matching its position to the official Bluebikes station list (`tools/stations.csv`, November 2026).
- Dock counts come from that list. One station is missing from it, so its dock count is set by hand in the script.
- The percentage that stays in town is trips that both start and end at a Watertown station, divided by all trips that touch one.

## Things to know

- Files before April 2023 don't record bike type, so the e-bike share only counts trips since then.
- A few trips have no end station (a bike left outside a dock). They count toward Watertown totals but appear under "Other" in destinations.
- Stations that have since moved or closed may fall under "Other" for municipality.
- Map markers work with mouse and touch but not the keyboard. The station table has the same numbers.

## Credits

- Trip data: [Bluebikes system data](https://www.bluebikes.com/system-data), published by Bluebikes. Check their terms before reusing the data elsewhere.
- Map data: &copy; [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors. By default the base map is OpenStreetMap's standard tiles turned grey, which is fine for a small site; its free tile server is meant for light use. For a cleaner look, get a free [CARTO basemaps key](https://carto.com/basemaps/apikey/) (no account needed) and paste it into `CARTO_KEY` in `index.html`; the page then uses CARTO's Positron and Dark Matter maps with the required CARTO attribution. To use another provider, change the tile URL in the `setTiles` function.
- Bike lanes and paths: the optional overlay on the map is [CyclOSM](https://www.cyclosm.org) ("lite" tiles), drawn from OpenStreetMap data and hosted by OpenStreetMap France under a fair-use policy. The overlay is on by default; set `SHOW_BIKE` to `false` in `index.html` to start with it off.
- Map library: [Leaflet](https://leafletjs.com) 1.9.4, BSD 2-Clause license (see `leaflet/LICENSE.txt`).

This is an independent project and is not affiliated with or endorsed by Bluebikes or its operators.
