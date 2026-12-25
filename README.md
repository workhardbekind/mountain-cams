# Mountain Cams

A single-page dashboard that puts the live mountain cameras for Mid-Atlantic ski resorts on one screen.

**Live:** https://skicams.workhardbekind.com

## What it shows

- 40 cameras across 16 resorts in Pennsylvania, Maryland, Virginia and West Virginia:
  Whitetail, Liberty Mountain, Roundtop, Seven Springs, Hidden Valley, Laurel Mountain, Jack Frost,
  Wisp, Bryce, Massanutten, Wintergreen, The Homestead, Timberline, Canaan Valley, Snowshoe and Winterplace.
- A snapshot per camera that refreshes every 60 seconds. Select a tile for the live player;
  the arrow keys step between cameras.
- Current temperature and the next seven days of forecast snowfall for each resort, from
  [Open-Meteo](https://open-meteo.com/) (model estimates, refreshed every 15 minutes).
- How much of each resort is open: the percentage and count of open trails (lifts where a resort
  gives no trail count), or the opening date before the season starts. See "Percent open" below.
- Filters for open or closed resorts and for a minimum percentage open. Resorts with no recent
  report match neither.
- Region filters, favorites (kept in the browser) and an optional snowfall animation.

## How it works

The page is `www/index.html`: no build step, no dependencies, and no backend beyond the optional
conditions script. The page embeds each
camera provider's own player and hotlinks its snapshot image, so the feeds stay with their owners:

| Provider | Resorts |
|---|---|
| Brownrice | Whitetail, Liberty Mountain, Roundtop, Seven Springs, Hidden Valley, Laurel Mountain, Jack Frost |
| ResortCams | Wisp, Bryce, Massanutten, Wintergreen, The Homestead, Timberline, Snowshoe, Winterplace |
| IPCamLive | Canaan Valley |

To add or change a camera, edit the `RESORTS` list near the top of the script, and add the resort's
coordinates to `GEO` for weather.

The page looks for an optional backdrop at `www/bg.webp`. It is not included in this repository;
drop in any image you have the rights to use, or leave it out for a plain dark background.

## Percent open

Browsers can't read the snow reports directly, so a small script collects them:

```sh
python3 tools/update-conditions.py
```

It reads the [OnTheSnow](https://www.onthesnow.com/) state snow-report tables and writes
`www/conditions.json` (not committed), which the page picks up on its own. Run it on a schedule;
every 30 minutes is plenty. It needs only Python 3. Without the file the page simply leaves the
figure out, and numbers older than 36 hours are hidden. To add a resort, add its OnTheSnow path to
`RESORTS` in the script. Laurel Mountain isn't listed on OnTheSnow, so it shows no open figure.

## Run it

```sh
docker compose up -d
```

Then open http://localhost:8848. Any static web server pointed at `www/` works just as well.

## Notes

Camera feeds and snapshots belong to the resorts and their camera providers and can change or go
offline without notice. This project is not affiliated with any resort or provider.
