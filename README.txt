Blue Bikes in Watertown, MA
===========================

What is here
  index.html      the website
  data.json       the trip data it reads (keep it in the same folder as index.html)
  leaflet/        the map library, included so nothing is downloaded from a CDN
  tools/          the script and station list that rebuild data.json (optional)

The map draws its background from OpenStreetMap tiles, so the page needs an
internet connection when someone opens it. Everything else works offline.

Put it online for free with GitHub Pages
  1. Create a free account at github.com and make a new PUBLIC repository,
     for example "watertown-bikes".
  2. Click "Add file", then "Upload files". Drag in the CONTENTS of this folder:
     index.html, data.json and the leaflet folder (the tools folder is optional).
     Click "Commit changes".
  3. Open Settings, then Pages. Under "Build and deployment" choose
     "Deploy from a branch", pick the main branch and the / (root) folder, and Save.
  4. After a minute or two the address appears at the top of that page,
     like https://yourname.github.io/watertown-bikes/ . Send it to your friends.
  Cloudflare Pages and Netlify also work: drag this folder onto their upload box.

Try it on your own computer first
  Open a terminal in this folder and run:  python3 -m http.server 8000
  Then visit http://localhost:8000
  (Opening index.html by double-click will not work, because browsers block
  a page from loading data.json when it is opened as a plain file.)

Update the data when Bluebikes posts a new month
  1. Download the monthly trip files from https://s3.amazonaws.com/hubway-data/index.html
     (most are .zip, some are plain .csv) and unzip them all into one folder.
  2. Run:  python3 tools/process_trips.py <that folder> tools/stations.csv data.json
     It takes a few minutes and needs only Python 3.
  3. Upload the new data.json to your repository, replacing the old one.

Notes
  - Everything here is public once uploaded. The trip data is already public.
  - Map tiles: OpenStreetMap's free tile server is meant for light use and the
    attribution line on the map must stay. For a busy site use a tile provider
    such as CARTO, Stadia Maps or MapTiler and change the URL in index.html.
  - Map markers can be hovered and clicked but cannot be reached with the keyboard;
    the "Station by station" table has the same numbers.
