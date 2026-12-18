# HA Restart Overlay

[![Validate](https://github.com/Starf0x/ha-restart-overlay/actions/workflows/validate.yaml/badge.svg)](https://github.com/Starf0x/ha-restart-overlay/actions/workflows/validate.yaml)
[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz/)

Covers the whole Home Assistant frontend with an animated "Restarting" screen while Home Assistant
restarts, and removes it once Core is fully `RUNNING` again. No more staring at a broken dashboard.

[![Open your Home Assistant instance and open this repository in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Starf0x&repository=ha-restart-overlay&category=plugin)

![Landscape preview](https://raw.githubusercontent.com/Starf0x/ha-restart-overlay/main/docs/preview-landscape.png)

<img src="https://raw.githubusercontent.com/Starf0x/ha-restart-overlay/main/docs/preview-portrait.png" alt="Portrait preview" width="220">

- Ships two animated GIFs: 21:9 landscape for desktops and tablets (fills ultrawide screens), portrait for phones.
- Images are pre-fetched into memory, so they still show while the server is down.
- 1.5 s delay before showing, so short network blips and app resume don't flash it.
- After reconnect, it waits until HA reports state `RUNNING` before hiding.
- Tap or click the dot in the centre of the ring to dismiss it until HA is back.
- Own image possible via `?image=`; if no image loads, a built-in CSS animation is shown.
- No dependencies, no custom integration. One JS module.

## Install

### HACS / Marketplace (recommended)

One click: [![Open your Home Assistant instance and open this repository in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Starf0x&repository=ha-restart-overlay&category=plugin)

Or by hand:


1. HACS (or the Marketplace in Home Assistant 2026.11+) → ⋮ → **Custom repositories** → add this repository's URL, category **Dashboard**.
2. Install **HA Restart Overlay**. HACS registers it as a dashboard resource
   (`/hacsfiles/ha-restart-overlay/ha-restart-overlay.js`, type *JavaScript Module*).
3. Optional: use your own image by editing the resource URL (Settings → Dashboards → ⋮ → Resources):

   ```
   /hacsfiles/ha-restart-overlay/ha-restart-overlay.js?image=/local/my-image.png
   ```
4. Hard-refresh browsers and force-close the companion app so the module loads.

### Manual

1. Copy everything in `dist/` (the script and both GIFs) to `/config/www/` (served as `/local/`).
2. Optional: your own image instead, e.g. `/config/www/my-image.png` (see step 3).
3. Register the module in `configuration.yaml`:

   ```yaml
   frontend:
     extra_module_url:
       - /local/ha-restart-overlay.js?v=1
   ```

   For a different image: `- /local/ha-restart-overlay.js?v=1&image=/local/my-image.png`
4. Restart Home Assistant once, then hard-refresh. Bump `v=` after updates to bust the cache.

## Preview

Open a dashboard, press F12 and run `haRestartOverlay.show()` (and `haRestartOverlay.hide()`).

## Tweaking

Constants at the top of the script: `SHOW_DELAY_MS`, `POLL_MS`. The landscape GIF is shown with
`cover`, the portrait one with `contain` on a gradient matching its edges; edit the `cssText` in `show()` to change that.

## Notes

- The overlay only attaches after login (it needs the frontend's websocket connection).
- It does not appear on the login screen.
- The dashboard resource (HACS) only loads on dashboards; `extra_module_url` loads on every frontend page (incl. settings).

## Restarting wallpaper (phone wallpaper / overlay image)

`wallpaper/build.py` draws a "Home Assistant · Restarting" screen (dark blue gradient, spinning arc,
pulsing dots) and writes three files to `wallpaper/output/`:

| File | What |
|---|---|
| `ha-restarting-wallpaper.png` | Still, 1179×2556 (iPhone 15 Pro portrait) |
| `ha-restarting-wallpaper.mp4` | 3 s seamless loop, 30 fps, H.264, 1178×2556 (H.264 needs even sizes) |
| `ha-restarting-wallpaper.gif` | Same loop as GIF (~1.5 MB). The overlay ships a copy in `dist/image/`: copy it there again after a rebuild |

Regenerate everything with one command (needs Python 3 + Pillow and `ffmpeg` on PATH):

```
python wallpaper/build.py
```

Uses Segoe UI on Windows, falls back to DejaVu Sans elsewhere. Sizes, colours and texts are constants at
the top of the script. Origin: `make_wallpaper.py` + `animate_wallpaper.py` from the 2026-12-14 session,
merged into one script with relative paths (2026-12-18).

## License

MIT

## Changelog

See [CHANGELOG.md](CHANGELOG.md).
