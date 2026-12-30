# Changelog

- 0.0.71: now an integration instead of a dashboard resource, so the overlay loads on every page. Fixes clean installs, where the default Home page and Settings never loaded it. Script moved from `dist/` to `custom_components/ha_restart_overlay/frontend/`. `dist/` stays as an identical copy until the Marketplace lists this as an integration, so the old listing keeps installing.
- 0.0.68: GIFs moved next to the script (`dist/`) so HACS/Marketplace installs ship them; `image/` subfolder still read for older installs. README with previews, ready for the HACS default list.
- 0.0.65: tapping/clicking the centre dot of the ring (or the built-in animation's logo) dismisses the overlay until HA is back; the next outage shows it again.
- 0.0.62: landscape GIF widened to 2560x1080 (21:9) and shown with `cover`, so ultrawide (34") screens are
  filled without seams; 16:9 screens only lose empty background at the sides.
- 0.0.59: landscape GIF `dist/image/ha-restarting-wallpaper-landscape.gif` (1920x1080, full rings) is used when the
  window is wider than tall; portrait GIF otherwise. Build both with `python wallpaper/build.py`
  (or `... landscape` / `... portrait`). Build on Windows: the design uses Segoe UI, Linux falls back to DejaVu.
- 0.0.56: side bars use a vertical gradient sampled from the GIF's edges (top #0b1d35 → bottom #030710).
- 0.0.53: bundled GIF `dist/image/ha-restarting-wallpaper.gif` (portrait 1179x2556, 1.5 MB) is used by default,
  loaded relative to the script. Order: `?image=` → bundled GIF → `/local/ha-restart-overlay.gif` → built-in animation.
  Manual install: copy the `image` folder next to the script. Check after a HACS install that the GIF is served
  (HACS subfolder handling not yet verified).
- 0.0.50: built-in animation fallback (closed shadow root, respects reduced motion), `VERSION` const +
  console log, `window.haRestartOverlay` preview hooks.
- Tested in headless Chromium with a fake HA connection: overlay appears after 1.5 s on disconnect,
  stays while state is not `RUNNING`, hides once `RUNNING`. Tested in real HA 2026-12-18 (phone + 34" ultrawide).
- Wallpaper build verified 2026-12-18 09:02 (Linux VM, DejaVu font): PNG 1179×2556, MP4 90 frames, GIF 90 frames.
