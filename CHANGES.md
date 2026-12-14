# What's new

## Fewer stations wrongly shown as closed

A station is now drawn grey only if it is missing from the current station list and has had no trips in the last two months. Twelve stations that are still in use, including Harvard Square at Brattle St / Eliot St, no longer show as grey.

## Break down trips by rider type

**Trips by month** has a new "Break down by" control:

- **Trip location** splits each bar into trips that stay in Watertown and trips to or from elsewhere (the original view).
- **Rider type** splits each bar into members and casual riders.
- **Location and rider type** shows all four groups at once.

It works for a month or a year, for all of Watertown or one station, and follows the All, Starts and Ends switch. The table view now lists member counts and member share too. `data.json` is about 0.6 MB larger because it now records member counts alongside the existing ones.

## Smaller, Watertown-only data file

The data file no longer carries system-wide counts for stations outside Watertown, which nothing on the page used. `data.json` is about 25% smaller. Every number on the page is unchanged.

When a station is selected, the map dots are also drawn smaller so the numbered partners stay readable.

## Explore one station at a time

Click any station on the map to focus the page on it. Click it again to clear.

- **Trips by month or year** shows only that station's trips, split into trips that stay in Watertown and trips that go elsewhere.
- **When people ride** shows that station's hour-of-day pattern. Dashed lines show all Watertown trips for comparison.
- **Where trips go** shows the municipalities at the other end of that station's trips.
- **Busiest stations panel** lists the ten stations it trades the most trips with. Those ten are numbered 1 to 10 on the map.

An **All / Starts / Ends** switch above the map narrows all of these to trips that start at, or end at, the station. With no station selected, the switch applies to all Watertown stations.

Hour-of-day data is kept for Watertown stations only. Selecting a station elsewhere leaves "When people ride" on all Watertown trips.

## Map

- Every station can be clicked and has a tooltip, not only those in Watertown.
- Stations that are no longer in the current station list (closed, moved or renamed) are drawn as grey dots, with a note in their tooltip. They now take the municipality of the nearest current station, so far fewer trips fall under "Other or unmatched" in **Where trips go**.
- All stations are sized on one shared scale of trips. Selecting a station re-sizes every dot to show trips with that station.
- The map follows the Period menu.
- A **Trip lines** button hides or shows the lines between stations.
- The base map is a simpler grey version of OpenStreetMap.
- A **Bike lanes and paths** button shows cycling infrastructure from CyclOSM over the base map. It is on by default and can be switched off. This overlay is in the self-hosted version only, because it loads map tiles.

## Top 10 destinations and starts

- New sections ranking the stations where trips end and where trips begin.
- A menu shows the top 10, 25, 50 or all stations.
- **Exclude Watertown stations** leaves in-town stations out.
- **All trips** uses the same counts as the map. **Watertown only** counts a Watertown station only for trips to or from another Watertown station.

## Time controls

- A **Period** menu limits every section to all months, one year, or one month. It opens on the latest year.
- **Group time series by** month or year applies to every time-based chart and table.
- The yearly chart adds a second axis for active docks.

## Other changes

- The headline now shows total trips, and the first tile shows the share of trips that start and end in Watertown.
- Stations no longer in service appear in grey italics in the tables.
- A **Network growth** chart of active Watertown stations replaces the live station feed. The count drops when a station is removed, for example in January 2021 when the N. Beacon St station's last trip was in December 2020.
- Data now runs from July 2020 to November 2026.
- Watertown St at 5th Ave is listed with 18 docks.
- The "About the data" text has been rewritten.

## Running your own copy

- The site can be hosted anywhere that serves static files, with Leaflet bundled. See the README for GitHub Pages and local setup.
- If the `leaflet/` folder is missing, the page loads Leaflet from a CDN.
- `data.json` has new fields for hour of day by station. It also holds system-wide trip counts per station and month that the page does not use yet. These can be removed from `tools/process_trips.py` to shrink the file by about 0.4 MB.
- `tools/process_trips.py` now reads every row of every file, so a full rebuild takes about 5 minutes.
