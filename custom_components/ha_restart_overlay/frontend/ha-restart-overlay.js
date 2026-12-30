/*
 * HA restart overlay
 * Covers the whole Home Assistant frontend with an image while the connection
 * to HA is down (restart) and removes it once HA is fully running again.
 *
 * Loaded on every page by the ha_restart_overlay integration.
 * Optional: append `?image=/local/your-image.gif` to the module URL to set the image.
 * If the image can't be preloaded, a built-in animation is shown instead.
 * Version 0.0.71 — 2026-12-30
 */
(() => {
  if (window.haRestartOverlay) return; // already loaded, e.g. by an older manual install
  // Image order: ?image= on the module URL (used for every screen shape), then the GIFs bundled
  // next to this script (portrait for phones, landscape for wide screens), then
  // /local/ha-restart-overlay.gif. If none loads, the built-in animation is used.
  const custom = new URL(import.meta.url).searchParams.get("image");
  // Bundled GIFs sit next to this script (older manual installs used an `image/` subfolder).
  const bundled = (name) => [
    new URL(`${name}.gif`, import.meta.url).href,
    new URL(`image/${name}.gif`, import.meta.url).href,
  ];
  const IMAGE_URLS = {
    portrait: [custom, ...bundled("ha-restarting-wallpaper"), "/local/ha-restart-overlay.gif"],
    landscape: [custom, ...bundled("ha-restarting-wallpaper-landscape"), "/local/ha-restart-overlay.gif"],
  };
  const SHOW_DELAY_MS = 1500; // ignore blips / app resume from background
  const POLL_MS = 2000; // how often to check "is HA running yet" after reconnect
  const OVERLAY_ID = "ha-restart-overlay";
  const VERSION = "0.0.71";

  const images = {}; // shape -> blob URL once preloaded; none = use built-in animation
  let connected = true; // websocket connected
  let running = true; // HA core reports state RUNNING
  let showTimer = null;
  let dismissed = false; // user tapped the centre dot: stay hidden until HA is back
  let pollTimer = null;
  let attachedConnection = null;

  // The server is down while the overlay is needed, so the image must already
  // be in memory. Fetch it now and keep it as a blob URL.
  const preload = async (shape) => {
    for (const url of IMAGE_URLS[shape].filter(Boolean)) {
      try {
        const r = await fetch(url);
        if (!r.ok) continue;
        images[shape] = URL.createObjectURL(await r.blob());
        return;
      } catch {
        /* try the next one */
      }
    }
  };
  preload("portrait").then(() => preload("landscape"));

  // Built-in animation: needs no network, so it always works while HA is down.
  const BUILTIN_HTML = `
    <style>
      :host{all:initial}
      .wrap{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;
        justify-content:center;gap:28px;background:radial-gradient(circle at center,#0d2a3f 0%,#05101a 70%);
        font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:#e6f3ff}
      .logo{position:relative;width:160px;height:160px}
      .ring{position:absolute;inset:0;border-radius:50%;border:6px solid rgba(3,169,244,.18);
        border-top-color:#03a9f4;animation:spin 1.1s linear infinite}
      svg{position:absolute;inset:34px;animation:pulse 2s ease-in-out infinite}
      .txt{font-size:20px;letter-spacing:.04em;opacity:.9}
      .dots::after{content:"";animation:dots 1.5s steps(4,end) infinite}
      @keyframes spin{to{transform:rotate(360deg)}}
      @keyframes pulse{0%,100%{transform:scale(1);opacity:.85}50%{transform:scale(1.08);opacity:1}}
      @keyframes dots{0%{content:""}25%{content:"."}50%{content:".."}75%{content:"..."}}
      @media (prefers-reduced-motion:reduce){.ring,svg,.dots::after{animation:none}}
    </style>
    <div class="wrap">
      <div class="logo">
        <div class="ring"></div>
        <svg viewBox="0 0 24 24" fill="none" stroke="#03a9f4" stroke-width="1.6"
             stroke-linecap="round" stroke-linejoin="round">
          <path d="M3 11.5 12 4l9 7.5"/><path d="M5.5 9.5V20h13V9.5"/>
          <circle cx="12" cy="13.5" r="1.6" fill="#03a9f4"/>
          <path d="M12 15.1V20M12 17.5l-2.5-2M12 16.5l2.5-2"/>
        </svg>
      </div>
      <div class="txt">Home Assistant is restarting<span class="dots"></span></div>
    </div>`;

  // Centre dot of the ring in each bundled GIF, in image pixels: tapping it dismisses the overlay.
  const DOTS = {
    portrait: { w: 1179, h: 2556, x: 589.5, y: 1000, r: 34 },
    landscape: { w: 2560, h: 1080, x: 1280, y: 386, r: 19 },
  };
  const dismiss = () => {
    dismissed = true;
    hide();
  };
  const hitsDot = (ev, dot, fit) => {
    const s = (fit === "cover" ? Math.max : Math.min)(innerWidth / dot.w, innerHeight / dot.h);
    const cx = (innerWidth - dot.w * s) / 2 + dot.x * s;
    const cy = (innerHeight - dot.h * s) / 2 + dot.y * s;
    const r = Math.max(dot.r * s * 1.8, 28); // generous target for fingers
    return Math.hypot(ev.clientX - cx, ev.clientY - cy) <= r;
  };

  const show = () => {
    if (dismissed || document.getElementById(OVERLAY_ID)) return;
    const wide = innerWidth >= innerHeight;
    const imageSrc = wide
      ? images.landscape || images.portrait
      : images.portrait || images.landscape;
    // The 21:9 landscape GIF fills any landscape screen (only empty background is cropped);
    // the portrait GIF is fitted whole.
    const fit = wide && imageSrc === images.landscape ? "cover" : "contain";
    const el = document.createElement("div");
    el.id = OVERLAY_ID;
    el.style.cssText = [
      "position:fixed",
      "inset:0",
      "z-index:2147483647",
      // Side bars match the GIF's own edge colours, so a portrait GIF looks seamless on wide screens.
      imageSrc
        ? `background:url("${imageSrc}") center / ${fit} no-repeat, linear-gradient(#0b1d35, #0b1c31 25%, #0a1b2b 50%, #050c19 75%, #030710)`
        : "background:#000",
      "touch-action:none",
    ].join(";");
    if (imageSrc) {
      const dot = imageSrc === images.landscape ? DOTS.landscape : DOTS.portrait;
      el.addEventListener("click", (ev) => {
        if (hitsDot(ev, dot, fit)) dismiss();
      });
    } else {
      const root = el.attachShadow({ mode: "closed" });
      root.innerHTML = BUILTIN_HTML;
      root.querySelector(".logo").addEventListener("click", dismiss);
    }
    document.body.appendChild(el);
  };

  const hide = () => {
    clearTimeout(showTimer);
    showTimer = null;
    document.getElementById(OVERLAY_ID)?.remove();
  };

  const update = () => {
    if (connected && running) {
      dismissed = false;
      hide();
      return;
    }
    if (showTimer || document.getElementById(OVERLAY_ID)) return;
    showTimer = setTimeout(() => {
      showTimer = null;
      if (!(connected && running) && !document.hidden) show();
    }, SHOW_DELAY_MS);
  };

  // After the websocket is back, HA may still be starting up: wait for RUNNING.
  const checkRunning = (conn) => {
    clearTimeout(pollTimer);
    conn
      .sendMessagePromise({ type: "get_config" })
      .then((cfg) => {
        running = cfg.state === "RUNNING";
      })
      .catch(() => {
        running = false;
      })
      .finally(() => {
        update();
        if (connected && !running) {
          pollTimer = setTimeout(() => checkRunning(conn), POLL_MS);
        }
      });
  };

  const attach = (conn) => {
    attachedConnection = conn;
    conn.addEventListener("disconnected", () => {
      connected = false;
      running = false;
      clearTimeout(pollTimer);
      update();
    });
    conn.addEventListener("ready", () => {
      connected = true;
      checkRunning(conn);
    });
  };

  // `hass` appears on <home-assistant> only after login; wait for it.
  const waitForConnection = () => {
    const conn = document.querySelector("home-assistant")?.hass?.connection;
    if (conn && conn !== attachedConnection) {
      attach(conn);
      return;
    }
    setTimeout(waitForConnection, 500);
  };
  waitForConnection();
  console.info(`ha-restart-overlay ${VERSION}`);
  // Preview from the browser console: window.haRestartOverlay.show() / .hide()
  window.haRestartOverlay = { show, hide, version: VERSION };

  // Coming back to the app while HA is still down: show the overlay then.
  document.addEventListener("visibilitychange", () => {
    if (!document.hidden) update();
  });
})();
