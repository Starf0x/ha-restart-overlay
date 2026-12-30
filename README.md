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
- Loads on every page after login, including the default Home page and Settings. No YAML needed.

## Install

### HACS / Marketplace (recommended)

1. Open the repository in the Marketplace (Home Assistant 2026.11+) or HACS and install **HA Restart Overlay**:
   [![Open your Home Assistant instance and open this repository in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Starf0x&repository=ha-restart-overlay&category=integration)
2. Restart Home Assistant.
3. Settings → Devices & services → **Add integration** → **HA Restart Overlay**. Optional: fill in your own image, e.g. `/local/my-image.png`.
4. Hard-refresh browsers (Ctrl+F5) and force-close the companion app so the script loads.

Installed 0.0.68 or older? Remove it from the Marketplace/HACS first, and remove any `ha-restart-overlay.js` line from
`configuration.yaml` or the dashboard resources.

### Manual

Copy `custom_components/ha_restart_overlay/` to `/config/custom_components/` and continue with step 2 above.

## Preview

Open a dashboard, press F12 and run `haRestartOverlay.show()` (and `haRestartOverlay.hide()`).

## Tweaking

Constants at the top of the script: `SHOW_DELAY_MS`, `POLL_MS`. The landscape GIF is shown with
`cover`, the portrait one with `contain` on a gradient matching its edges; edit the `cssText` in `show()` to change that.

## Notes

- The overlay only attaches after login (it needs the frontend's websocket connection).
- It does not appear on the login screen.
- Up to 0.0.68 this was a dashboard resource. Home Assistant only loads those on Lovelace dashboards, not on the default Home page or in Settings, so on a clean install the overlay never appeared.

## Restarting wallpaper (phone wallpaper / overlay image)

`wallpaper/build.py` draws a "Home Assistant · Restarting" screen (dark blue gradient, spinning arc,
pulsing dots) and writes three files to `wallpaper/output/`:

| File | What |
|---|---|
| `ha-restarting-wallpaper.png` | Still, 1179×2556 (iPhone 15 Pro portrait) |
| `ha-restarting-wallpaper.mp4` | 3 s seamless loop, 30 fps, H.264, 1178×2556 (H.264 needs even sizes) |
| `ha-restarting-wallpaper.gif` | Same loop as GIF (~1.5 MB). The overlay ships a copy in `custom_components/ha_restart_overlay/frontend/`: copy it there again after a rebuild |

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
