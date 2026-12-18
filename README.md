# Mountain Cams

A single-page dashboard that puts the live mountain cameras for Mid-Atlantic ski resorts on one screen.

**Live:** https://skicams.workhardbekind.com

## What it shows

- 32 cameras across 12 resorts in Pennsylvania, Maryland, Virginia and West Virginia:
  Whitetail, Liberty Mountain, Roundtop, Wisp, Bryce, Massanutten, Wintergreen, The Homestead,
  Timberline, Canaan Valley, Snowshoe and Winterplace.
- A snapshot per camera that refreshes every 60 seconds. Select a tile for the live player;
  the arrow keys step between cameras.
- Current temperature and the next five days of forecast snowfall for each resort, from
  [Open-Meteo](https://open-meteo.com/) (model estimates, refreshed every 15 minutes).
- Region filters, favorites (kept in the browser) and an optional snowfall animation.

## How it works

Everything is in `www/index.html`: no build step, no backend, no dependencies. The page embeds each
camera provider's own player and hotlinks its snapshot image, so the feeds stay with their owners:

| Provider | Resorts |
|---|---|
| Brownrice | Whitetail, Liberty Mountain, Roundtop |
| ResortCams | Wisp, Bryce, Massanutten, Wintergreen, The Homestead, Timberline, Snowshoe, Winterplace |
| IPCamLive | Canaan Valley |

To add or change a camera, edit the `RESORTS` list near the top of the script, and add the resort's
coordinates to `GEO` for weather.

The page looks for an optional backdrop at `www/bg.webp`. It is not included in this repository;
drop in any image you have the rights to use, or leave it out for a plain dark background.

## Run it

```sh
docker compose up -d
```

Then open http://localhost:8848. Any static web server pointed at `www/` works just as well.

## Notes

Camera feeds and snapshots belong to the resorts and their camera providers and can change or go
offline without notice. This project is not affiliated with any resort or provider.
