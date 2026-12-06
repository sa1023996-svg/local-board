p = "index.html"
s = open(p, encoding="utf-8").read()

# 1) Rebrand "Local Chat Board" -> "SwiftCart"
s = s.replace("Local Chat Board", "SwiftCart")
s = s.replace("<title>SwiftCart</title>", "<title>SwiftCart - Local Market & Chat</title>")

# 2) Add Dark Mode CSS + Full-Screen Photo Viewer CSS
step1_css = """
    /* DARK MODE */
    body.dark-mode { background: #0f172a !important; color: #e2e8f0 !important; }
    body.dark-mode .box, body.dark-mode .card, body.dark-mode .noon-card, body.dark-mode .cat-item, body.dark-mode .prod-modal-card {
      background: #1e293b !important; color: #f1f5f9 !important; border-color: #334155 !important;
    }
    body.dark-mode input, body.dark-mode textarea, body.dark-mode select {
      background: #0f172a !important; color: #f8fafc !important; border-color: #475569 !important;
    }
    body.dark-mode .bottom-nav, body.dark-mode nav {
      background: #1e293b !important; border-top-color: #334155 !important;
    }
    body.dark-mode .noon-title, body.dark-mode .noon-shop { color: #e2e8f0 !important; }
    body.dark-mode .prod-spec-list { background: #0f172a !important; border-color: #334155 !important; }
    .dark-toggle-btn {
      position: fixed; top: 10px; right: 10px; z-index: 9500;
      width: 36px !important; height: 36px; border-radius: 50% !important;
      padding: 0 !important; margin: 0 !important;
      background: rgba(15,23,42,0.75) !important; color: #fde047 !important;
      border: 1.5px solid rgba(255,255,255,0.3) !important; font-size: 16px;
      display: flex; align-items: center; justify-content: center; cursor: pointer;
    }
    /* FULL-SCREEN PHOTO VIEWER */
    .full-img-modal {
      display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.94);
      z-index: 10050; justify-content: center; align-items: center; padding: 12px;
    }
    .full-img-modal img {
      max-width: 100%; max-height: 92vh; object-fit: contain; border-radius: 8px;
    }
"""
if "body.dark-mode" not in s:
    s = s.replace("</style>", step1_css + "\n  </style>", 1)

# 3) Add Dark Mode Floating Button + Full-Screen Image Modal HTML
step1_html = """  <!-- DARK MODE TOGGLE -->
  <button type="button" id="darkToggleBtn" class="dark-toggle-btn" onclick="toggleDarkMode()" title="Dark / Light Mode">🌙</button>

  <!-- FULL-SCREEN PHOTO MODAL -->
  <div id="fullImgModal" class="full-img-modal" onclick="closeFullImage()">
    <button type="button" onclick="closeFullImage()" style="position:absolute;top:14px;right:14px;width:38px;height:38px;margin:0;padding:0;border-radius:50%;background:rgba(255,255,255,0.2);color:#fff;font-size:18px;border:none;cursor:pointer;">✖</button>
    <img id="fullImgSrc" src="" onclick="event.stopPropagation()">
  </div>
</body>"""
if 'id="fullImgModal"' not in s:
    s = s.replace("</body>", step1_html, 1)

# 4) Auto-Pin Fixed Shop Location in sendShopPost (use saved shopProfile.shopLat/shopLng if available)
if "shopProfile.shopLat" not in s:
    s = s.replace(
        'lat: myLat, lng: myLng, deviceId, avatarUrl: shopProfile.photoUrl',
        'lat: shopProfile.shopLat || myLat, lng: shopProfile.shopLng || myLng, deviceId, avatarUrl: shopProfile.photoUrl'
    )

# 5) Add JS for Dark Mode, Full-Screen Image Click Delegation, and Auto-Pin Shop Location
step1_js = """    // --- STEP 1: DARK MODE, FULL-SCREEN PHOTO VIEWER & AUTO-PIN SHOP LOCATION ---
    window.toggleDarkMode = () => {
      const isDark = document.body.classList.toggle("dark-mode");
      localStorage.setItem("swiftcart_dark", isDark ? "1" : "0");
      const btn = document.getElementById("darkToggleBtn");
      if (btn) btn.innerText = isDark ? "☀️" : "🌙";
    };
    if (localStorage.getItem("swiftcart_dark") === "1") {
      document.body.classList.add("dark-mode");
      const btn = document.getElementById("darkToggleBtn");
      if (btn) btn.innerText = "☀️";
    }

    window.openFullImage = (src) => {
      if (!src) return;
      document.getElementById("fullImgSrc").src = src;
      document.getElementById("fullImgModal").style.display = "flex";
    };
    window.closeFullImage = () => {
      document.getElementById("fullImgModal").style.display = "none";
    };

    // Click any feed/product detail photo to open full-screen uncropped
    document.addEventListener("click", (e) => {
      const t = e.target;
      if (t && t.tagName === "IMG" && t.src && !t.closest("#fullImgModal") && !t.closest("#storyModal") && !t.closest(".noon-img-wrap") && !t.classList.contains("story-bg")) {
        if (t.id === "pdImg" || t.closest("#feed") || t.closest("#homeView") || t.closest("#profileView")) {
          openFullImage(t.src);
        }
      }
    });

    // Auto-Pin Shop Location once shop is created (stays fixed even if owner travels)
    setInterval(() => {
      if (typeof shopProfile !== "undefined" && shopProfile && shopProfile.name && !shopProfile.shopLat && myLat && myLng) {
        shopProfile.shopLat = myLat;
        shopProfile.shopLng = myLng;
        localStorage.setItem("shopProfile", JSON.stringify(shopProfile));
      }
    }, 3000);

    window.updateFixedShopLocation = () => {
      if (!myLat || !myLng) return alert("Please allow GPS location first.");
      if (typeof shopProfile !== "undefined") {
        shopProfile.shopLat = myLat;
        shopProfile.shopLng = myLng;
        localStorage.setItem("shopProfile", JSON.stringify(shopProfile));
        alert("📍 Shop location updated to your current spot!");
      }
    };

    // Initialize everything cleanly"""

if "window.toggleDarkMode" not in s:
    s = s.replace("    // Initialize everything cleanly", step1_js, 1)

open(p, "w", encoding="utf-8").write(s)
print("STEP 1 (SWIFTCART + DARK MODE + FULL PHOTO + FIXED SHOP LOCATION) DONE!")