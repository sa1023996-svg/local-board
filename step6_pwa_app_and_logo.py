import os, json, shutil

# 0) Prepare logo.png (auto-crop center square if Pillow is installed)
raw_logo = None
for cand in ["logo.png", "logo.jpg", "logo.jpeg", "swiftcart.png", "swiftcart.jpg"]:
    if os.path.exists(cand):
        raw_logo = cand
        break

if raw_logo:
    try:
        from PIL import Image
        im = Image.open(raw_logo).convert("RGBA")
        w, h = im.size
        if w != h:
            side = min(w, h)
            left = (w - side) // 2
            top = (h - side) // 2
            im = im.crop((left, top, left + side, top + side))
        im = im.resize((512, 512))
        im.save("logo.png", "PNG")
        print("Logo cropped & saved as 512x512 logo.png!")
    except Exception:
        if raw_logo != "logo.png":
            shutil.copyfile(raw_logo, "logo.png")
        print("Logo copied as logo.png!")
else:
    print("Note: logo.png not found yet in folder - place your logo.png in local-board folder and git push!")

# 1) Create manifest.json for Installable Android / iOS / Desktop App
manifest_data = {
    "name": "SwiftCart - Local Market & Chat",
    "short_name": "SwiftCart",
    "description": "3 KM Hyper-Local Shops, Jobs, Buy/Sell & Safe Community Chat",
    "start_url": "./index.html",
    "scope": "./",
    "display": "standalone",
    "orientation": "portrait",
    "background_color": "#0f172a",
    "theme_color": "#1d4ed8",
    "icons": [
        {
            "src": "logo.png",
            "sizes": "192x192",
            "type": "image/png",
            "purpose": "any maskable"
        },
        {
            "src": "logo.png",
            "sizes": "512x512",
            "type": "image/png",
            "purpose": "any maskable"
        }
    ]
}
with open("manifest.json", "w", encoding="utf-8") as mf:
    json.dump(manifest_data, mf, indent=2)

# 2) Create sw.js (Network-First Service Worker so new updates always load fast)
sw_code = """const CACHE_NAME = 'swiftcart-v1';
const ASSETS = ['./', './index.html', './manifest.json', './logo.png'];

self.addEventListener('install', (event) => {
  self.skipWaiting();
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(ASSETS).catch(() => {}))
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(self.clients.claim());
});

self.addEventListener('fetch', (event) => {
  if (event.request.method !== 'GET') return;
  event.respondWith(
    fetch(event.request)
      .then((res) => {
        const copy = res.clone();
        caches.open(CACHE_NAME).then((cache) => cache.put(event.request, copy)).catch(() => {});
        return res;
      })
      .catch(() => caches.match(event.request))
  );
});
"""
with open("sw.js", "w", encoding="utf-8") as sf:
    sf.write(sw_code)

# 3) Patch index.html with PWA Manifest, Favicon, Top Banner Logo & One-Tap Install Banner
p = "index.html"
s = open(p, encoding="utf-8").read()

pwa_head_tags = """  <link rel="manifest" href="manifest.json">
  <link rel="icon" type="image/png" href="logo.png">
  <link rel="apple-touch-icon" href="logo.png">
  <meta name="theme-color" content="#1d4ed8">
  <meta name="apple-mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
  <meta name="apple-mobile-web-app-title" content="SwiftCart">
</head>"""

if 'rel="manifest"' not in s:
    s = s.replace("</head>", pwa_head_tags, 1)

pwa_css = r"""
    /* STEP 6: ONE-TAP INSTALL APP BANNER */
    .pwa-install-bar {
      display: none; align-items: center; justify-content: space-between; gap: 8px;
      background: linear-gradient(135deg, #16a34a, #0d9488); color: #fff;
      padding: 9px 12px; border-radius: 12px; margin: 8px 0 10px 0;
      box-shadow: 0 4px 12px rgba(22,163,74,0.3);
    }
    .pwa-install-bar * { color: #fff !important; }
"""
if ".pwa-install-bar" not in s:
    s = s.replace("</style>", pwa_css + "\n  </style>", 1)

pwa_js = r"""    // --- STEP 6: PWA SERVICE WORKER, REAL LOGO & ONE-TAP INSTALL APP ---
    if ("serviceWorker" in navigator) {
      window.addEventListener("load", () => {
        navigator.serviceWorker.register("./sw.js").catch(() => {});
      });
    }

    let deferredInstallPrompt = null;

    (function setupSwiftCartLogoAndInstall() {
      // Replace plain 'S' icon box in top banner with actual logo.png
      document.querySelectorAll("div, span").forEach(el => {
        if (el.children.length === 0 && (el.innerText || "").trim() === "S" && el.offsetWidth >= 28 && el.offsetWidth <= 65) {
          el.style.padding = "0";
          el.style.overflow = "hidden";
          el.style.background = "transparent";
          el.innerHTML = `<img src="logo.png" alt="SwiftCart" style="width:100%;height:100%;object-fit:cover;border-radius:10px;display:block;">`;
        }
      });

      // Create One-Tap Install App Banner for non-technical users
      const isStandalone = window.matchMedia("(display-mode: standalone)").matches || window.navigator.standalone === true;
      if (isStandalone || localStorage.getItem("swiftcart_install_dismissed") === "1") return;

      const targetContainer = document.getElementById("homeView") || document.body;
      if (!document.getElementById("pwaInstallBanner")) {
        const bar = document.createElement("div");
        bar.id = "pwaInstallBanner";
        bar.className = "pwa-install-bar";
        bar.style.display = "flex";
        bar.innerHTML = `
          <div style="display:flex;align-items:center;gap:9px;min-width:0;">
            <img src="logo.png" style="width:36px;height:36px;border-radius:8px;object-fit:cover;background:#fff;flex-shrink:0;" onerror="this.style.display='none'">
            <div style="min-width:0;">
              <div style="font-weight:bold;font-size:13px;">📲 Install SwiftCart App</div>
              <div style="font-size:11px;opacity:0.92;">One-tap access on your Home Screen</div>
            </div>
          </div>
          <div style="display:flex;align-items:center;gap:6px;flex-shrink:0;">
            <button type="button" onclick="triggerSwiftInstall()" style="width:auto;margin:0;padding:7px 12px;background:#fff !important;color:#0f766e !important;font-weight:bold;border-radius:8px;font-size:12px;border:none;">Install</button>
            <button type="button" onclick="dismissSwiftInstall()" style="width:auto;margin:0;padding:4px 7px;background:rgba(0,0,0,0.2) !important;border:none;border-radius:6px;font-size:12px;">✖</button>
          </div>
        `;
        targetContainer.prepend(bar);
      }
    })();

    window.addEventListener("beforeinstallprompt", (e) => {
      e.preventDefault();
      deferredInstallPrompt = e;
      const bar = document.getElementById("pwaInstallBanner");
      if (bar) bar.style.display = "flex";
    });

    window.triggerSwiftInstall = async () => {
      if (deferredInstallPrompt) {
        deferredInstallPrompt.prompt();
        const choice = await deferredInstallPrompt.userChoice;
        if (choice && choice.outcome === "accepted") {
          const bar = document.getElementById("pwaInstallBanner");
          if (bar) bar.style.display = "none";
        }
        deferredInstallPrompt = null;
      } else {
        alert("📲 To install SwiftCart App on your phone:\n\n1. Tap the 3-dots menu (⋮) at top-right of Chrome (or Share button on iPhone).\n2. Tap 'Install App' or 'Add to Home Screen'.\n\nSwiftCart will appear with your blue 'S' icon like a real Play Store app!");
      }
    };

    window.dismissSwiftInstall = () => {
      localStorage.setItem("swiftcart_install_dismissed", "1");
      const bar = document.getElementById("pwaInstallBanner");
      if (bar) bar.style.display = "none";
    };

    // Initialize everything cleanly"""

if "setupSwiftCartLogoAndInstall" not in s:
    s = s.replace("    // Initialize everything cleanly", pwa_js, 1)

open(p, "w", encoding="utf-8").write(s)
print("STEP 6 (PWA APP + REAL SWIFTCART LOGO + INSTALL BANNER) DONE!")