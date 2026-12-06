import os, re, json, zlib, struct

p = "index.html"
s = open(p, encoding="utf-8").read()

m = re.search(r'firebasejs/([0-9.]+)/firebase-', s)
fb_ver = m.group(1) if m else "10.12.2"

# 0) Ensure 512x512 logo.png exists so Chrome/PWABuilder always installs as a REAL APP (not a shortcut)
if not os.path.exists("logo.png"):
    w, h = 512, 512
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        for x in range(w):
            # Clean royal blue gradient icon fallback
            r = int(29 + (x / w) * 20)
            g = int(78 + (y / h) * 45)
            b = int(216 + (y / h) * 25)
            raw.extend((r, g, b, 255))
    def png_chunk(tag, data):
        return struct.pack("!I", len(data)) + tag + data + struct.pack("!I", zlib.crc32(tag + data) & 0xffffffff)
    ihdr = struct.pack("!IIBBBBB", w, h, 8, 6, 0, 0, 0)
    png_bytes = b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", ihdr) + png_chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + png_chunk(b"IEND", b"")
    with open("logo.png", "wb") as lf:
        lf.write(png_bytes)
    print("Generated fallback 512x512 logo.png (replace with your 3D logo anytime).")

# 1) Create Play Store Privacy Policy file (privacy.html)
privacy_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>SwiftCart - Privacy Policy</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 720px; margin: 24px auto; padding: 0 16px; line-height: 1.6; color: #0f172a; }
    h1, h2 { color: #1d4ed8; }
  </style>
</head>
<body>
  <h1>SwiftCart Privacy Policy</h1>
  <p>Effective Date: December 2026</p>
  <p>SwiftCart provides a hyper-local 3 KM marketplace, self-service ordering, wholesale discovery, and community chat platform.</p>
  <h2>1. Information We Collect</h2>
  <ul>
    <li><strong>Account Details:</strong> Name, email address, and optional gender selection (used to enable automatic privacy controls).</li>
    <li><strong>Location:</strong> Approximate device location to show nearby 3 KM local shops, posts, and services.</li>
    <li><strong>User Content:</strong> Photos, shop catalogs, self-service orders, and messages submitted by users.</li>
  </ul>
  <h2>2. How We Use Information</h2>
  <p>Data is stored securely using Google Firebase (Authentication &amp; Firestore) solely to operate accounts, local discovery, merchant order notifications, and chat features. We never sell personal data to third parties.</p>
  <h2>3. Privacy &amp; Account Deletion</h2>
  <p>Users can lock their profile, block unknown messages, or log out at any time from Settings. To request full account deletion, contact SwiftCart support via the email registered on the Play Store listing.</p>
</body>
</html>
"""
with open("privacy.html", "w", encoding="utf-8") as pf:
    pf.write(privacy_html)

# 2) Update manifest.json & sw.js (bump cache to v2 so phones refresh immediately)
manifest_data = {
    "id": "/local-board/",
    "name": "SwiftCart - Local Market & Self-Service",
    "short_name": "SwiftCart",
    "description": "3 KM Local Shops, Hotel Self-Service QR Orders, All-India Wholesalers & Safe Community",
    "start_url": "./index.html",
    "scope": "./",
    "display": "standalone",
    "orientation": "portrait",
    "background_color": "#0f172a",
    "theme_color": "#1d4ed8",
    "icons": [
        {"src": "logo.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
        {"src": "logo.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}
    ]
}
with open("manifest.json", "w", encoding="utf-8") as mf:
    json.dump(manifest_data, mf, indent=2)

sw_code = """const CACHE_NAME = 'swiftcart-v2';
const ASSETS = ['./', './index.html', './manifest.json', './logo.png'];

self.addEventListener('install', (event) => {
  self.skipWaiting();
  event.waitUntil(caches.open(CACHE_NAME).then((c) => c.addAll(ASSETS).catch(() => {})));
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  if (event.request.method !== 'GET') return;
  event.respondWith(
    fetch(event.request)
      .then((res) => {
        const copy = res.clone();
        caches.open(CACHE_NAME).then((c) => c.put(event.request, copy)).catch(() => {});
        return res;
      })
      .catch(() => caches.match(event.request))
  );
});
"""
with open("sw.js", "w", encoding="utf-8") as sf:
    sf.write(sw_code)

# 3) Add QRCode JS library in <head> for 100% Free Printable Shop QR Poster
qr_script_tag = '  <script src="https://cdn.jsdelivr.net/npm/qrcode@1.5.3/build/qrcode.min.js"></script>\n</head>'
if "qrcode.min.js" not in s:
    s = s.replace("</head>", qr_script_tag, 1)

# 4) Master CSS
master_css = r"""
    /* === FINAL MASTER SWIFTCART STYLES === */
    .swift-top-header {
      display: flex; align-items: center; justify-content: space-between;
      padding: 8px 4px 10px 4px; margin-bottom: 6px;
      background: transparent !important; border: none !important;
    }
    .swift-brand-logo {
      font-size: 25px; font-weight: 900; letter-spacing: -0.6px;
      color: #1d4ed8; cursor: pointer; user-select: none;
    }
    body.dark-mode .swift-brand-logo { color: #60a5fa !important; }
    .swift-screen-heading { font-size: 22px; font-weight: 800; color: #0f172a; }
    body.dark-mode .swift-screen-heading { color: #f8fafc !important; }

    .top-right-circles { display: flex; align-items: center; gap: 7px; }
    .top-circle-btn {
      width: 34px !important; height: 34px; border-radius: 50% !important;
      padding: 0 !important; margin: 0 !important;
      background: #e2e8f0 !important; color: #0f172a !important;
      border: 1.5px solid #cbd5e1 !important;
      font-size: 11px !important; font-weight: 800;
      display: inline-flex; align-items: center; justify-content: center;
      cursor: pointer; position: relative;
    }
    body.dark-mode .top-circle-btn {
      background: #1e293b !important; color: #f8fafc !important; border-color: #475569 !important;
    }
    .top-friends-circle {
      width: 40px !important; height: 40px; border-radius: 50% !important;
      padding: 0 !important; margin: 0 !important;
      background: linear-gradient(135deg, #2563eb, #1d4ed8) !important;
      color: #ffffff !important; border: none !important;
      font-size: 18px !important;
      display: inline-flex; align-items: center; justify-content: center;
      cursor: pointer; position: relative;
      box-shadow: 0 3px 10px rgba(37, 99, 235, 0.35);
    }
    .req-dot-badge {
      position: absolute; top: -2px; right: -2px;
      background: #ef4444; color: #fff; font-size: 9px; font-weight: bold;
      min-width: 16px; height: 16px; border-radius: 10px;
      display: none; align-items: center; justify-content: center; padding: 0 3px;
    }

    /* Hide old floating moon/sun & all inline on-screen Back buttons (100% Native Mobile Back) */
    .dark-toggle-btn { display: none !important; }
    #waRichHeader > button:first-child { display: none !important; }

    /* Noon-Style 2-Column Square Product Grid */
    .noon-square-grid {
      display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; margin-top: 10px;
    }
    .noon-sq-card {
      background: #fff; border-radius: 12px; overflow: hidden;
      border: 1px solid #e2e8f0; display: flex; flex-direction: column;
      cursor: pointer; position: relative;
    }
    body.dark-mode .noon-sq-card {
      background: #1e293b !important; border-color: #334155 !important; color: #f1f5f9 !important;
    }
    .noon-sq-img-box {
      width: 100%; aspect-ratio: 1 / 1; background: #f1f5f9;
      display: flex; align-items: center; justify-content: center;
      overflow: hidden; position: relative;
    }
    body.dark-mode .noon-sq-img-box { background: #0f172a !important; }
    .noon-sq-img-box img { width: 100%; height: 100%; object-fit: cover; }
    .noon-add-plus-card {
      border: 2px dashed #2563eb !important;
      align-items: center; justify-content: center; text-align: center;
      min-height: 195px; padding: 12px;
    }
    .noon-sq-info { padding: 8px 9px; }
    .noon-sq-price { font-size: 16px; font-weight: 900; color: #16a34a; }
    body.dark-mode .noon-sq-price { color: #4ade80 !important; }
    .noon-sq-name {
      font-size: 12px; font-weight: 600; margin-top: 2px;
      white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
    }
    .noon-sq-shop {
      font-size: 10px; opacity: 0.78; margin-top: 3px;
      white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
    }

    /* Merchant Roles, Subtabs, Tokens & 3-Digit Pickup PIN */
    .role-pick-card {
      border-radius: 14px; padding: 14px; margin-bottom: 10px; cursor: pointer;
      border: 2px solid #cbd5e1; background: #fff; display: flex; align-items: center; gap: 12px;
    }
    body.dark-mode .role-pick-card {
      background: #1e293b !important; border-color: #475569 !important; color: #f1f5f9 !important;
    }
    .m-subtabs { display: grid; grid-template-columns: repeat(4, 1fr); gap: 5px; margin-bottom: 10px; }
    .m-tab-btn {
      padding: 8px 2px !important; margin: 0 !important; font-size: 10px !important;
      font-weight: bold; border-radius: 8px !important;
      background: #e2e8f0 !important; color: #1e293b !important; border: none !important;
    }
    body.dark-mode .m-tab-btn { background: #334155 !important; color: #e2e8f0 !important; }
    .m-tab-btn.active { background: #2563eb !important; color: #fff !important; }

    .token-card {
      border-radius: 12px; padding: 12px; margin-bottom: 10px;
      background: #fff; border: 1.5px solid #cbd5e1; cursor: pointer;
    }
    body.dark-mode .token-card {
      background: #1e293b !important; border-color: #475569 !important; color: #f1f5f9 !important;
    }
    .big-token-num {
      font-size: 24px; font-weight: 900; color: #f59e0b;
      background: rgba(245, 158, 11, 0.14); padding: 3px 11px;
      border-radius: 10px; display: inline-block;
    }
    .pickup-pin-pill {
      display: inline-block; font-size: 13px; font-weight: 900; letter-spacing: 1px;
      background: rgba(22, 163, 74, 0.16); color: #16a34a;
      border: 1px solid rgba(22, 163, 74, 0.45);
      padding: 3px 9px; border-radius: 8px; margin-top: 4px;
    }
    body.dark-mode .pickup-pin-pill { color: #4ade80 !important; }
    .invoice-box {
      border: 2px dashed #16a34a; border-radius: 12px; padding: 12px;
      background: rgba(22, 163, 74, 0.08); margin-top: 8px;
    }
    .wholesale-badge {
      background: #ea580c; color: #fff; font-size: 9px; font-weight: bold;
      padding: 2px 5px; border-radius: 4px;
    }
"""
if "FINAL MASTER SWIFTCART STYLES" not in s:
    s = s.replace("</style>", master_css + "\n  </style>", 1)

# 5) Master Modals HTML (NO on-screen Back buttons — 100% Native Mobile Back)
master_html = r"""  <!-- FULL SHOP STOREFRONT MODAL -->
  <div id="shopStorefrontModal" class="full-page-modal" style="z-index:9955;">
    <div id="shopStorefrontBody"></div>
  </div>

  <!-- MERCHANT ADD / EDIT NOON-STYLE ITEM MODAL -->
  <div id="merchantItemModal" class="full-page-modal" style="z-index:9965;">
    <div style="max-width:420px;margin:auto;">
      <div style="text-align:center;margin-bottom:10px;">
        <strong id="mItemModalTitle" style="font-size:17px;">➕ Add Shop Item</strong>
      </div>
      <div class="box" style="text-align:center;">
        <div id="mItemPhotoPreview" style="width:155px;height:155px;margin:0 auto 10px auto;border-radius:12px;background:#0f172a;display:flex;align-items:center;justify-content:center;overflow:hidden;border:2px dashed #3b82f6;">
          <span style="font-size:36px;">📷</span>
        </div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:10px;">
          <button type="button" onclick="document.getElementById('mItemCamFile').click()" style="margin:0;padding:10px;background:#2563eb;color:#fff;font-weight:bold;border-radius:8px;font-size:13px;">📷 Camera</button>
          <button type="button" onclick="document.getElementById('mItemGalFile').click()" style="margin:0;padding:10px;background:#0d9488;color:#fff;font-weight:bold;border-radius:8px;font-size:13px;">🖼️ Gallery</button>
        </div>
        <input type="file" id="mItemCamFile" accept="image/*" capture="environment" style="display:none;" onchange="handleMerchantItemPhoto(this)">
        <input type="file" id="mItemGalFile" accept="image/*" style="display:none;" onchange="handleMerchantItemPhoto(this)">

        <input type="number" id="mItemPriceBox" placeholder="₹ Enter Price (Required, e.g. 50)" style="margin-bottom:8px;font-size:16px;font-weight:bold;">
        <input type="text" id="mItemNameBox" placeholder="Item Name (Optional)" style="margin-bottom:8px;">
        <select id="mItemCatBox" style="margin-bottom:10px;">
          <option value="Food">🍔 Food / Hotel / Mithai</option>
          <option value="Grocery">🥦 Grocery / Kirana</option>
          <option value="Fashion">👕 Fashion / Kapda</option>
          <option value="Mobiles">📱 Mobiles</option>
          <option value="Medical">💊 Medical</option>
          <option value="Electronics">🎧 Electronics</option>
          <option value="Services">🛠️ Services</option>
        </select>
        <button type="button" onclick="saveMerchantNoonItem()" style="background:#16a34a;color:#fff;font-weight:bold;padding:11px;border-radius:8px;margin-bottom:8px;">💾 Save Item Card</button>
        <button type="button" id="mItemDeleteBtn" onclick="deleteMerchantNoonItem()" style="display:none;background:#ef4444;color:#fff;font-weight:bold;padding:9px;border-radius:8px;">🗑️ Delete Item</button>
      </div>
    </div>
  </div>

  <!-- CUSTOMER HOTEL SELF-SERVICE ORDER, QR PAYMENT & PICKUP PIN MODAL -->
  <div id="selfServiceOrderModal" class="full-page-modal" style="z-index:9970;">
    <div style="text-align:center;margin-bottom:10px;">
      <strong id="ssShopTitle" style="font-size:17px;">🍽️ Self-Service Order</strong>
    </div>
    <div id="ssMenuStepBox">
      <div class="box" style="font-size:12px;margin-bottom:8px;">
        <strong>⚡ Skip the Queue:</strong> Select items, pay via Shop QR Code, and receive your <strong>Order Number + Secret 3-Digit Pickup PIN</strong>!
      </div>
      <div id="ssMenuItemsList"></div>
      <div class="box" style="margin-top:10px;">
        <div style="display:flex;justify-content:space-between;font-weight:bold;font-size:15px;margin-bottom:8px;">
          <span>Total Amount:</span>
          <span id="ssTotalAmt" style="color:#16a34a;">₹0</span>
        </div>
        <button type="button" onclick="proceedToQrPayment()" style="background:#2563eb;color:#fff;font-weight:bold;padding:11px;border-radius:8px;">📲 Proceed to QR Payment</button>
      </div>
    </div>

    <div id="ssQrPayBox" class="box" style="display:none;text-align:center;">
      <div style="font-weight:bold;font-size:15px;margin-bottom:6px;">📲 Scan &amp; Pay via UPI / Bank QR</div>
      <div id="ssQrImgHolder" style="margin:10px auto;"></div>
      <div id="ssPaySummary" style="font-size:14px;font-weight:bold;color:#16a34a;margin-bottom:8px;"></div>
      <input type="text" id="ssCustNameInp" placeholder="Your Name" style="margin-bottom:6px;">
      <input type="text" id="ssTxnRefInp" placeholder="UPI Ref / Last 4 digits (Optional)" style="margin-bottom:8px;">
      <button type="button" onclick="confirmSelfServiceOrder()" style="background:#16a34a;color:#fff;font-weight:bold;padding:11px;border-radius:8px;">✅ Payment Done — Generate Invoice &amp; PIN</button>
    </div>

    <div id="ssGeneratedInvoiceBox" style="display:none;"></div>
  </div>

  <!-- 5-TAP SECRET PASSWORD ADMIN PANEL MODAL -->
  <div id="swiftAdminModal" class="full-page-modal" style="z-index:9990;">
    <div style="text-align:center;margin-bottom:12px;">
      <strong style="font-size:17px;">🛡️ SwiftCart Admin Panel</strong>
    </div>
    <div id="adminStatsGrid" style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:12px;"></div>
    <div style="font-weight:bold;margin:8px 0 6px 0;">🏭 All-India Wholesaler Approval</div>
    <div id="adminWholesalersList" style="margin-bottom:12px;"></div>
    <div style="font-weight:bold;margin-bottom:6px;">📋 Recent Posts Moderation</div>
    <div id="adminPostsList"></div>
  </div>
</body>"""
if 'id="shopStorefrontModal"' not in s:
    s = s.replace("</body>", master_html, 1)

# 6) Master JavaScript (All Features Combined Cleanly)
master_js = r"""    // === FINAL MASTER SWIFTCART SYSTEM ===
    const SWIFTCART_FB_VER = "__FB_VER__";
    const ADMIN_PASS = "admin123";
    let brandTapCount = 0;
    let brandTapTimer = null;
    let selectedShopCategory = "All";
    let allMerchantsList = [];
    let allSelfServiceOrders = [];
    let knownPendingOrderIds = new Set();
    let initialOrdersLoaded = false;
    let activeMerchantSubTab = "catalog"; // catalog | pending | closed | setup
    let editingNoonItemIdx = -1;
    let tempNoonPhotoUrl = "";
    let activeSelfServiceMerchant = null;
    let ssCartQty = {};
    let deepLinkHandled = false;

    // 1) Audible Ringtone Generator (Works for both Merchant & Added Staff)
    function ringMerchantOrderBell() {
      try {
        const Ctx = window.AudioContext || window.webkitAudioContext;
        if (!Ctx) return;
        const ctx = new Ctx();
        [0, 0.35, 0.7, 1.1, 1.45, 1.8].forEach((offset, idx) => {
          const osc = ctx.createOscillator();
          const gain = ctx.createGain();
          osc.type = "triangle";
          osc.frequency.value = idx % 2 === 0 ? 880 : 1174;
          gain.gain.setValueAtTime(0.32, ctx.currentTime + offset);
          gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + offset + 0.3);
          osc.connect(gain);
          gain.connect(ctx.destination);
          osc.start(ctx.currentTime + offset);
          osc.stop(ctx.currentTime + offset + 0.32);
        });
      } catch (e) {}
    }

    // 2) Clean Top Bar (No Blue Banner, No Top Language Box) + Top-Right [EN/हिं] [🌙] [💬 Friends]
    function buildSwiftTopHeader() {
      document.querySelectorAll("div").forEach(el => {
        if (el.id === "swiftTopHeaderBar") return;
        const txt = (el.innerText || "").trim();
        if (txt.includes("SwiftCart") && txt.includes("Location is ON") && el.offsetHeight < 120) {
          el.style.display = "none";
        }
      });
      const oldLangSel = document.querySelector("select");
      if (oldLangSel && oldLangSel.parentElement && !oldLangSel.closest("#shopsView, #buySellView, #profileView, #myShopProfileModal, #merchantView, #merchantItemModal, #swiftAuthModal")) {
        oldLangSel.parentElement.style.display = "none";
      }

      // Remove on-screen Back buttons inside existing modals (100% Native Mobile Back)
      ["threeLinesSettingsModal", "swiftSettingsSubPanel"].forEach(id => {
        const el = document.getElementById(id);
        if (el) {
          el.querySelectorAll("button").forEach(b => {
            if (/back/i.test(b.innerText || "")) b.style.display = "none";
          });
        }
      });

      let bar = document.getElementById("swiftTopHeaderBar");
      if (!bar) {
        bar = document.createElement("div");
        bar.id = "swiftTopHeaderBar";
        bar.className = "swift-top-header";
        const hv = document.getElementById("homeView");
        if (hv && hv.parentElement) hv.parentElement.prepend(bar);
        else document.body.prepend(bar);
      }
      renderSwiftTopHeader(typeof getActuallyVisibleTab === "function" ? getActuallyVisibleTab() : "home");
    }

    window.cycleSwiftLanguage = () => {
      const sel = document.querySelector("select");
      const cur = localStorage.getItem("swiftcart_lang_short") || "EN";
      const next = cur === "EN" ? "हिं" : "EN";
      localStorage.setItem("swiftcart_lang_short", next);
      if (sel) {
        const targetOpt = Array.from(sel.options).find(o =>
          next === "हिं" ? /hi|hindi|हिन्दी/i.test(o.value + o.text) : /en|english/i.test(o.value + o.text)
        );
        if (targetOpt) {
          sel.value = targetOpt.value;
          sel.dispatchEvent(new Event("change"));
        }
      }
      renderSwiftTopHeader(typeof getActuallyVisibleTab === "function" ? getActuallyVisibleTab() : "home");
    };

    window.handleSwiftBrandTap = () => {
      brandTapCount++;
      clearTimeout(brandTapTimer);
      brandTapTimer = setTimeout(() => { brandTapCount = 0; }, 2500);
      if (brandTapCount >= 5) {
        brandTapCount = 0;
        const pass = prompt("🔐 Enter Admin Panel Password:");
        if (pass === ADMIN_PASS) openSwiftAdminPanel();
        else if (pass !== null) alert("❌ Wrong Password.");
      }
    };

    window.renderSwiftTopHeader = (tab) => {
      const bar = document.getElementById("swiftTopHeaderBar");
      if (!bar) return;
      tab = (tab || "home").toLowerCase();
      const langCode = localStorage.getItem("swiftcart_lang_short") || "EN";
      const isDark = document.body.classList.contains("dark-mode");
      const themeIcon = isDark ? "☀️" : "🌙";

      const titleMap = { shops: "Shops", buysell: "Buy & Sell", merchant: "Merchant", friends: "Friends" };
      const leftHtml = (tab === "home" || tab === "profile")
        ? `<div class="swift-brand-logo" onclick="handleSwiftBrandTap()">SwiftCart</div>`
        : `<div class="swift-screen-heading">${titleMap[tab] || "SwiftCart"}</div>`;

      const pendingCount = (typeof allFriendReqs !== "undefined" ? allFriendReqs : [])
        .filter(r => r.toId === deviceId && r.status === "pending").length;

      bar.innerHTML = `
        ${leftHtml}
        <div class="top-right-circles">
          <button type="button" class="top-circle-btn" onclick="cycleSwiftLanguage()" title="Language">${langCode}</button>
          <button type="button" class="top-circle-btn" onclick="toggleDarkMode();renderSwiftTopHeader('${tab}')" title="Theme">${themeIcon}</button>
          <button type="button" class="top-friends-circle" onclick="switchToMainTab('friends', true)" title="Friends & Messages">
            💬
            <span class="req-dot-badge" style="display:${pendingCount > 0 ? 'flex' : 'none'};">${pendingCount}</span>
          </button>
        </div>
      `;
    };

    // 3) 5-Tab Bottom Bar: Home | Shops | Buy/Sell | Merchant | Profile (Friends moved to Top-Right)
    (function setupFiveTabBottomNav() {
      const nav = typeof getBottomNavEl === "function" ? getBottomNavEl() : null;
      if (nav) {
        const btns = Array.from(nav.querySelectorAll("button"));
        const friendsNavBtn = btns.find(b => /Friends/i.test(b.innerText || ""));
        if (friendsNavBtn && !document.getElementById("navMerchantBtn")) {
          friendsNavBtn.id = "navMerchantBtn";
          friendsNavBtn.innerHTML = "🧾<br>Merchant";
          friendsNavBtn.onclick = (e) => {
            e.preventDefault();
            e.stopPropagation();
            switchToMainTab("merchant", true);
          };
        }
      }
      const hv = document.getElementById("homeView");
      if (hv && !document.getElementById("merchantView")) {
        const mv = document.createElement("div");
        mv.id = "merchantView";
        mv.className = hv.className;
        mv.style.display = "none";
        hv.parentElement.appendChild(mv);
      }
    })();

    // 4) Strict Visibility of Floating Call Icon: REMOVED from Home; ONLY on Friends screen
    getActuallyVisibleTab = function() {
      const isVis = (id) => {
        const el = document.getElementById(id);
        return el && el.style.display !== "none" && el.offsetParent !== null;
      };
      if (isVis("merchantView")) return "merchant";
      if (isVis("shopsView")) return "shops";
      if (isVis("buySellView")) return "buysell";
      if (isVis("friendsView")) return "friends";
      if (isVis("profileView")) return "profile";
      if (isVis("homeView")) return "home";
      return typeof currentMainTab !== "undefined" ? currentMainTab : "home";
    };

    window.updateFloatingCallVisibility = () => {
      const btn = document.getElementById("floatingLiveCallBtn");
      if (!btn) return;
      if (sessionStorage.getItem("swiftcart_call_fab_dismissed") === "1") {
        btn.style.display = "none";
        return;
      }
      const activeTab = getActuallyVisibleTab();
      const isOverlayOpen = document.body.classList.contains("hide-bottom-nav");
      if (!isOverlayOpen && activeTab === "friends") {
        btn.style.display = "flex";
        btn.title = "Friends Live Voice Table";
      } else {
        btn.style.display = "none";
      }
    };

    // 5) Clean Login | Create Screen (Name, Male/Female, Email + Password, Eye Toggle, Reliable Firebase Auth)
    (async function setupReliableSwiftLogin() {
      const modal = document.getElementById("swiftAuthModal");
      if (modal) {
        const card = modal.querySelector(".auth-card");
        if (card) {
          card.innerHTML = `
            <div style="text-align:center;margin-bottom:12px;">
              <div style="font-size:26px;font-weight:900;color:#2563eb;">SwiftCart</div>
            </div>
            <div class="auth-tabs">
              <button type="button" id="authTabLogin" class="auth-tab-btn active" onclick="switchAuthMode('login')">🔑 Login</button>
              <button type="button" id="authTabSignup" class="auth-tab-btn" onclick="switchAuthMode('signup')">✨ Create</button>
            </div>
            <div id="signupExtraFields" style="display:none;">
              <input type="text" id="authNameInp" placeholder="Your Full Name" style="margin-bottom:8px;">
              <div class="gender-grid">
                <button type="button" id="genMaleBtn" class="gender-btn" onclick="selectSignupGender('male')">👨 Male</button>
                <button type="button" id="genFemaleBtn" class="gender-btn" onclick="selectSignupGender('female')">👩 Female</button>
              </div>
              <div id="femalePrivacyHint" style="display:none;font-size:11px;color:#be185d;font-weight:bold;margin-bottom:8px;">
                🔒 Auto-Safety ON: Profile Lock &amp; Unknown Message Block enabled.
              </div>
            </div>
            <input type="email" id="authEmailInp" placeholder="Email ID (e.g. name@gmail.com)" style="margin-bottom:8px;">
            <div style="position:relative;margin-bottom:10px;">
              <input type="password" id="authPassInp" placeholder="Password (min 6 characters)" style="margin-bottom:0;padding-right:40px;">
              <button type="button" onclick="const i=document.getElementById('authPassInp');i.type=i.type==='password'?'text':'password';" style="position:absolute;right:6px;top:50%;transform:translateY(-50%);width:30px;height:30px;margin:0;padding:0;background:transparent;border:none;font-size:15px;">👁️</button>
            </div>
            <button type="button" id="authSubmitBtn" onclick="submitSwiftAuth()" style="background:#2563eb;color:#fff;font-weight:bold;padding:11px;border-radius:10px;">🚀 Login</button>
            <div style="text-align:center;margin-top:10px;font-size:12px;">
              <span onclick="resetSwiftPassword()" style="color:#2563eb;cursor:pointer;font-weight:bold;">Forgot Password?</span>
            </div>
          `;
        }
      }

      try {
        const appMod = await import(`https://www.gstatic.com/firebasejs/${SWIFTCART_FB_VER}/firebase-app.js`);
        const authMod = await import(`https://www.gstatic.com/firebasejs/${SWIFTCART_FB_VER}/firebase-auth.js`);
        fbAuthMod = authMod;
        fbAuthInstance = authMod.getAuth(appMod.getApp());

        authMod.onAuthStateChanged(fbAuthInstance, (user) => {
          if (typeof updateAccountCardUI === "function") updateAccountCardUI(user);
          if (!user) {
            const authEl = document.getElementById("swiftAuthModal");
            if (authEl) {
              switchAuthMode("login");
              authEl.style.display = "flex";
            }
          } else {
            const authEl = document.getElementById("swiftAuthModal");
            if (authEl) authEl.style.display = "none";
          }
        });

        window.submitSwiftAuth = async () => {
          const email = (document.getElementById("authEmailInp").value || "").trim().toLowerCase();
          const pass = (document.getElementById("authPassInp").value || "").trim();
          if (!email || !email.includes("@")) return alert("Please enter a valid Email ID.");
          if (pass.length < 6) return alert("Password must be at least 6 characters.");

          const sessionToken = "sess_" + Date.now() + "_" + Math.random().toString(36).slice(2, 8);
          try {
            if (authMode === "signup") {
              const fullName = (document.getElementById("authNameInp").value || "").trim();
              if (!fullName) return alert("Please enter your Name.");
              if (!selectedGender) return alert("Please select Male or Female.");

              localStorage.setItem("swiftcart_session_token", sessionToken);
              const cred = await fbAuthMod.createUserWithEmailAndPassword(fbAuthInstance, email, pass);

              const isFemale = selectedGender === "female";
              privacySettings.profileLock = isFemale;
              privacySettings.unknownMsg = !isFemale;
              savePrivacySettings();

              if (typeof userProfile !== "undefined") {
                userProfile.name = fullName;
                userProfile.gender = selectedGender;
                localStorage.setItem("userProfile", JSON.stringify(userProfile));
              }

              await setDoc(doc(db, "auth_accounts", cred.user.uid), {
                uid: cred.user.uid,
                email,
                name: fullName,
                gender: selectedGender,
                deviceId,
                activeSessionToken: sessionToken,
                userProfile: typeof userProfile !== "undefined" ? userProfile : { name: fullName },
                shopProfile: typeof shopProfile !== "undefined" ? shopProfile : {},
                privacySettings,
                createdAt: Date.now()
              });

              document.getElementById("swiftAuthModal").style.display = "none";
              if (typeof renderFacebookUserProfile === "function") renderFacebookUserProfile();
            } else {
              localStorage.setItem("swiftcart_session_token", sessionToken);
              const cred = await fbAuthMod.signInWithEmailAndPassword(fbAuthInstance, email, pass);

              const accSnap = await getDoc(doc(db, "auth_accounts", cred.user.uid));
              if (accSnap.exists()) {
                const d = accSnap.data();
                if (d.userProfile && typeof userProfile !== "undefined") {
                  Object.assign(userProfile, d.userProfile);
                  localStorage.setItem("userProfile", JSON.stringify(userProfile));
                }
                if (d.shopProfile && typeof shopProfile !== "undefined") {
                  Object.assign(shopProfile, d.shopProfile);
                  localStorage.setItem("shopProfile", JSON.stringify(shopProfile));
                }
                if (d.privacySettings) {
                  Object.assign(privacySettings, d.privacySettings);
                  savePrivacySettings();
                }
              }

              await setDoc(doc(db, "auth_accounts", cred.user.uid), {
                email,
                activeSessionToken: sessionToken,
                lastLoginAt: Date.now()
              }, { merge: true });

              document.getElementById("swiftAuthModal").style.display = "none";
              if (typeof renderFacebookUserProfile === "function") renderFacebookUserProfile();
            }
          } catch (err) {
            const code = err.code || "";
            if (code.includes("invalid-credential") || code.includes("wrong-password") || code.includes("user-not-found")) {
              alert("❌ Wrong Email or Password. New user? Tap 'Create' tab.");
            } else if (code.includes("email-already-in-use")) {
              alert("⚠️ Email already registered. Tap 'Login' tab.");
            } else {
              alert("⚠️ " + (err.message || code));
            }
          }
        };
      } catch (e) {
        console.warn("Auth init:", e);
      }
    })();

    // 6) Complete Navigation Switching (5 Bottom Tabs + Top-Right Friends + Native Back)
    const _prevSwitchMaster = typeof switchToMainTab === "function" ? switchToMainTab : null;
    switchToMainTab = function(tab, pushHistory = true) {
      tab = (tab || "home").toLowerCase();
      const mv = document.getElementById("merchantView");
      const mBtn = document.getElementById("navMerchantBtn");
      const fv = document.getElementById("friendsView");

      if (tab === "merchant" || tab === "friends") {
        const prevTab = currentMainTab;
        currentMainTab = tab;
        sessionStorage.setItem("swiftcart_active_tab", tab);
        setBottomBarVisible(true);
        ["homeView", "shopsView", "buySellView", "friendsView", "merchantView", "profileView"].forEach(id => {
          const el = document.getElementById(id);
          if (el) el.style.display = "none";
        });
        const nav = getBottomNavEl();
        if (nav) nav.querySelectorAll("button").forEach(b => b.classList.remove("active"));

        if (tab === "merchant") {
          if (mBtn) mBtn.classList.add("active");
          if (mv) { mv.style.display = "block"; renderMerchantDashboard(); }
        } else {
          if (fv) fv.style.display = "block";
          if (typeof window.switchInboxFolder === "function") window.switchInboxFolder(activeInboxFolder || "personal");
        }

        renderSwiftTopHeader(tab);
        updateFloatingCallVisibility();
        if (!isHandlingPopState) {
          try {
            if (pushHistory && prevTab === "home") history.pushState({ tab, sub: null }, "", "#" + tab);
            else history.replaceState({ tab, sub: null }, "", "#" + tab);
          } catch (e) {}
        }
        return;
      }

      if (mv) mv.style.display = "none";
      if (mBtn) mBtn.classList.remove("active");
      if (_prevSwitchMaster) _prevSwitchMaster(tab, pushHistory);
      if (tab === "shops") renderCustomerShopsMarketplace();
      if (tab === "profile" && typeof renderFacebookUserProfile === "function") renderFacebookUserProfile();
      renderSwiftTopHeader(tab);
      updateFloatingCallVisibility();
    };

    // Sync clicks on bottom nav buttons
    document.addEventListener("click", (e) => {
      const btn = e.target.closest("button");
      if (!btn) return;
      const nav = getBottomNavEl();
      if (nav && nav.contains(btn) && btn.id !== "navMerchantBtn") {
        const mv = document.getElementById("merchantView");
        const mBtn = document.getElementById("navMerchantBtn");
        if (mv) mv.style.display = "none";
        if (mBtn) mBtn.classList.remove("active");
        const txt = (btn.innerText || "").trim();
        let t = "home";
        if (txt.includes("Shops")) t = "shops";
        else if (txt.includes("Buy/Sell")) t = "buysell";
        else if (txt.includes("Profile")) t = "profile";
        setTimeout(() => {
          renderSwiftTopHeader(t);
          updateFloatingCallVisibility();
          if (t === "shops") renderCustomerShopsMarketplace();
        }, 40);
      }
    });

    // Clean Profile Tab (No My Shop button for regular users + Language row)
    const _prevFbProfileM = typeof renderFacebookUserProfile === "function" ? renderFacebookUserProfile : null;
    renderFacebookUserProfile = function() {
      if (_prevFbProfileM) _prevFbProfileM();
      const fbWrap = document.getElementById("fbProfileContainer");
      if (!fbWrap) return;
      fbWrap.querySelectorAll("button").forEach(b => {
        if ((b.innerText || "").includes("My Shop")) {
          b.innerHTML = "✏️ Edit Profile";
          b.onclick = () => toggleFbProfileEdit();
        }
      });
      const langCur = (localStorage.getItem("swiftcart_lang_short") || "EN") === "हिं" ? "हिन्दी (Hindi)" : "English";
      if (!document.getElementById("fbProfileLangRow")) {
        const glanceParent = fbWrap.querySelector(".fb-prof-wrap > div:last-child");
        if (glanceParent) {
          const lRow = document.createElement("div");
          lRow.id = "fbProfileLangRow";
          lRow.style.cssText = "display:flex;justify-content:space-between;align-items:center;margin-top:10px;padding-top:8px;border-top:1px solid rgba(148,163,184,0.2);font-size:13px;";
          lRow.innerHTML = `
            <span>🌐 App Language: <strong>${langCur}</strong></span>
            <button type="button" onclick="cycleSwiftLanguage();renderFacebookUserProfile()" style="width:auto;margin:0;padding:4px 10px;background:#2563eb;color:#fff;border-radius:6px;font-size:11px;">Change</button>
          `;
          glanceParent.appendChild(lRow);
        }
      }
    };

    // 7) SHOPS TAB: Remove My Shop / Post Offer buttons + Noon Mixed Item Grid -> Full Shop Storefront
    window.filterShopCat = (cat, el) => {
      selectedShopCategory = cat || "All";
      document.querySelectorAll("#shopCatGrid .cat-item").forEach(c => c.classList.remove("active"));
      if (el) el.classList.add("active");
      renderCustomerShopsMarketplace();
    };

    window.renderCustomerActiveInvoices = () => {
      const box = document.getElementById("customerOrdersBanner");
      if (!box) return;
      const myOrders = allSelfServiceOrders.filter(o => o.customerId === deviceId).slice(0, 3);
      if (myOrders.length === 0) { box.innerHTML = ""; return; }
      box.innerHTML = myOrders.map(o => `
        <div class="invoice-box" style="margin-bottom:8px;">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
            <div>
              <div style="font-size:10px;font-weight:bold;opacity:0.8;">ORDER NUMBER</div>
              <span class="big-token-num">#${o.tokenNumber}</span><br>
              <span class="pickup-pin-pill">🔐 PIN: ${o.pickupPin || '---'}</span>
            </div>
            <div style="text-align:right;font-size:12px;">
              <strong>${o.merchantName}</strong><br>
              Total: <strong>₹${o.totalAmount}</strong><br>
              <span style="color:${o.status === 'completed' ? '#16a34a' : '#f59e0b'};font-weight:bold;">
                ${o.status === 'completed' ? '✅ Completed' : (o.status === 'ready' ? '📦 Ready for Pickup!' : '🍳 Preparing...')}
              </span>
            </div>
          </div>
        </div>
      `).join("");
    };

    window.renderCustomerShopsMarketplace = () => {
      const sv = document.getElementById("shopsView");
      if (!sv) return;

      // Remove My Shop & Post Offer buttons from Local Shops header
      sv.querySelectorAll("button").forEach(b => {
        const t = (b.innerText || "").trim();
        if (t.includes("My Shop") || t.includes("Post Offer")) b.style.display = "none";
      });

      const feedBox = document.getElementById("shopsFeed");
      if (!feedBox) return;

      const mixedCards = [];
      allMerchantsList.forEach(m => {
        const isWholesale = m.reachMode === "all_india_wholesaler";
        // Wholesalers show across All-India unless explicitly blocked by Admin
        if (isWholesale && m.wholesalerBlocked === true) return;
        const inRange = isWholesale || !myLat || !m.lat || getDistanceKM(myLat, myLng, m.lat, m.lng) <= 3;
        if (!inRange) return;

        (m.menuItems || []).forEach((it, idx) => {
          const itemCat = it.category || m.category || "Food";
          if (selectedShopCategory !== "All" && itemCat !== selectedShopCategory) return;
          mixedCards.push({ merchant: m, item: it, itemIdx: idx, isWholesale });
        });
      });

      const legacyBiz = allPosts.filter(p => {
        if (p.type !== "Business") return false;
        if (myLat && p.lat && getDistanceKM(myLat, myLng, p.lat, p.lng) > 3) return false;
        if (selectedShopCategory !== "All" && (p.category || "Food") !== selectedShopCategory) return false;
        return true;
      });

      let html = `<div id="customerOrdersBanner"></div>`;
      if (mixedCards.length === 0 && legacyBiz.length === 0) {
        html += `<div class="box" style="text-align:center;margin-top:10px;">No items in <strong>${selectedShopCategory}</strong> within 3 KM yet.</div>`;
      } else {
        html += `<div class="noon-square-grid">`;
        mixedCards.forEach(entry => {
          const m = entry.merchant;
          const it = entry.item;
          const imgHtml = it.photoUrl ? `<img src="${it.photoUrl}" loading="lazy">` : `<span style="font-size:42px;">🛍️</span>`;
          html += `
            <div class="noon-sq-card" onclick="openShopStorefront('${m.merchantId}')">
              <div class="noon-sq-img-box">
                ${imgHtml}
                ${entry.isWholesale ? `<span class="wholesale-badge" style="position:absolute;top:6px;left:6px;">ALL-INDIA</span>` : ""}
              </div>
              <div class="noon-sq-info">
                <div class="noon-sq-price">₹${it.price}</div>
                ${it.name ? `<div class="noon-sq-name">${it.name}</div>` : ""}
                <div class="noon-sq-shop">🏪 ${m.name}</div>
              </div>
            </div>
          `;
        });
        legacyBiz.forEach(p => {
          const imgHtml = p.imageUrl ? `<img src="${p.imageUrl}" loading="lazy">` : `<span style="font-size:40px;">🏪</span>`;
          html += `
            <div class="noon-sq-card" onclick="openChatWith('${p.deviceId}', '${(p.name || 'Shop').replace(/'/g, '')}', 'business')">
              <div class="noon-sq-img-box">${imgHtml}</div>
              <div class="noon-sq-info">
                <div class="noon-sq-price">${p.price ? '₹' + p.price : 'Offer'}</div>
                <div class="noon-sq-name">${p.text || 'Local Offer'}</div>
                <div class="noon-sq-shop">🏪 ${p.name || 'Shop'}</div>
              </div>
            </div>
          `;
        });
        html += `</div>`;
      }

      feedBox.innerHTML = html;
      renderCustomerActiveInvoices();
    };

    window.openShopStorefront = (merchantId) => {
      const m = allMerchantsList.find(x => x.merchantId === merchantId);
      if (!m) return;
      const modal = document.getElementById("shopStorefrontModal");
      const body = document.getElementById("shopStorefrontBody");
      const safeName = (m.name || "Shop").replace(/'/g, "");
      const shopAv = m.photoUrl
        ? `<img src="${m.photoUrl}" style="width:74px;height:74px;border-radius:50%;object-fit:cover;border:3px solid #2563eb;">`
        : `<div style="width:74px;height:74px;border-radius:50%;background:#2563eb;color:#fff;font-size:32px;display:flex;align-items:center;justify-content:center;margin:auto;">🏪</div>`;

      const items = m.menuItems || [];
      body.innerHTML = `
        <div class="box" style="text-align:center;">
          ${shopAv}
          <h2 style="margin:6px 0 2px 0;font-size:21px;">${m.name}</h2>
          ${m.deliveryAvailable ? `<div style="font-size:11px;color:#16a34a;font-weight:bold;margin-bottom:4px;">🚚 Delivery Available</div>` : ""}
          ${m.reachMode === 'all_india_wholesaler' ? `<div style="margin-top:2px;"><span class="wholesale-badge">🇮🇳 ALL-INDIA WHOLESALER${m.minOrderQty ? ' • Min: ' + m.minOrderQty : ''}</span></div>` : ""}
          <div style="display:grid;grid-template-columns:${m.bizMode === 'hotel_selfservice' ? '1fr 1fr' : '1fr'};gap:8px;margin-top:12px;">
            ${m.bizMode === 'hotel_selfservice'
              ? `<button type="button" onclick="openCustomerSelfService('${m.merchantId}')" style="margin:0;padding:10px;background:#f59e0b;color:#fff;font-weight:bold;border-radius:8px;font-size:13px;">🍽️ Self-Service Order</button>`
              : ""}
            <button type="button" onclick="document.getElementById('shopStorefrontModal').style.display='none';openChatWith('${m.merchantId}', '${safeName}', 'business')" style="margin:0;padding:10px;background:#2563eb;color:#fff;font-weight:bold;border-radius:8px;font-size:13px;">💬 Chat with Shop</button>
          </div>
        </div>

        <div style="font-weight:bold;margin:10px 0 4px 0;">🛍️ All Items in ${m.name} (${items.length})</div>
        <div class="noon-square-grid">
          ${items.map(it => `
            <div class="noon-sq-card" onclick="${m.bizMode === 'hotel_selfservice' ? `openCustomerSelfService('${m.merchantId}')` : `document.getElementById('shopStorefrontModal').style.display='none';openChatWith('${m.merchantId}', '${safeName}', 'business')`}">
              <div class="noon-sq-img-box">
                ${it.photoUrl ? `<img src="${it.photoUrl}" loading="lazy">` : `<span style="font-size:40px;">📦</span>`}
              </div>
              <div class="noon-sq-info">
                <div class="noon-sq-price">₹${it.price}</div>
                ${it.name ? `<div class="noon-sq-name">${it.name}</div>` : ""}
              </div>
            </div>
          `).join("") || "<div class='box' style='grid-column:1/-1;'>No items added yet.</div>"}
        </div>
      `;
      modal.style.display = "block";
      setBottomBarVisible(false);
      pushSubScreenState("storefront");
    };

    // 8) CUSTOMER HOTEL SELF-SERVICE ORDER + BANK QR + 3-DIGIT PICKUP PIN
    window.openCustomerSelfService = (merchantId) => {
      const m = allMerchantsList.find(x => x.merchantId === merchantId);
      if (!m) return;
      activeSelfServiceMerchant = m;
      ssCartQty = {};
      document.getElementById("ssShopTitle").innerText = "🍽️ " + m.name;
      document.getElementById("ssMenuStepBox").style.display = "block";
      document.getElementById("ssQrPayBox").style.display = "none";
      document.getElementById("ssGeneratedInvoiceBox").style.display = "none";

      const items = (m.menuItems && m.menuItems.length > 0) ? m.menuItems : [{ name: "Special Combo", price: 50 }];
      document.getElementById("ssMenuItemsList").innerHTML = items.map((it, i) => `
        <div class="box" style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
          <div style="display:flex;align-items:center;gap:8px;">
            ${it.photoUrl ? `<img src="${it.photoUrl}" style="width:44px;height:44px;border-radius:8px;object-fit:cover;">` : ""}
            <div>
              <strong>${it.name || 'Item #' + (i + 1)}</strong>
              <div style="font-size:13px;color:#16a34a;font-weight:bold;">₹${it.price}</div>
            </div>
          </div>
          <div style="display:flex;align-items:center;gap:8px;">
            <button type="button" onclick="changeSsQty(${i}, -1)" style="width:30px;height:30px;margin:0;padding:0;background:#334155;color:#fff;border-radius:6px;">-</button>
            <strong id="ssQty_${i}">0</strong>
            <button type="button" onclick="changeSsQty(${i}, 1)" style="width:30px;height:30px;margin:0;padding:0;background:#2563eb;color:#fff;border-radius:6px;">+</button>
          </div>
        </div>
      `).join("");
      updateSsTotal();
      document.getElementById("selfServiceOrderModal").style.display = "block";
      setBottomBarVisible(false);
      pushSubScreenState("selfservice");
    };

    window.changeSsQty = (idx, delta) => {
      ssCartQty[idx] = Math.max(0, (ssCartQty[idx] || 0) + delta);
      const qEl = document.getElementById("ssQty_" + idx);
      if (qEl) qEl.innerText = ssCartQty[idx];
      updateSsTotal();
    };

    function updateSsTotal() {
      if (!activeSelfServiceMerchant) return 0;
      const items = (activeSelfServiceMerchant.menuItems && activeSelfServiceMerchant.menuItems.length > 0)
        ? activeSelfServiceMerchant.menuItems : [{ name: "Special Combo", price: 50 }];
      let total = 0;
      items.forEach((it, idx) => { total += (ssCartQty[idx] || 0) * it.price; });
      document.getElementById("ssTotalAmt").innerText = "₹" + total;
      return total;
    }

    window.proceedToQrPayment = () => {
      const total = updateSsTotal();
      if (total <= 0) return alert("Please select at least 1 item.");
      document.getElementById("ssMenuStepBox").style.display = "none";
      document.getElementById("ssQrPayBox").style.display = "block";
      document.getElementById("ssPaySummary").innerText = `Payable Amount: ₹${total} to ${activeSelfServiceMerchant.name}`;
      const qrHolder = document.getElementById("ssQrImgHolder");
      qrHolder.innerHTML = activeSelfServiceMerchant.qrCodeUrl
        ? `<img src="${activeSelfServiceMerchant.qrCodeUrl}" style="max-width:215px;border-radius:10px;border:2px solid #2563eb;">`
        : `<div class="box">📲 Pay ₹${total} via UPI / counter to <strong>${activeSelfServiceMerchant.name}</strong></div>`;
    };

    window.confirmSelfServiceOrder = async () => {
      const total = updateSsTotal();
      const items = (activeSelfServiceMerchant.menuItems && activeSelfServiceMerchant.menuItems.length > 0)
        ? activeSelfServiceMerchant.menuItems : [{ name: "Special Combo", price: 50 }];
      const orderedItems = [];
      items.forEach((it, idx) => {
        if ((ssCartQty[idx] || 0) > 0) orderedItems.push({ name: it.name || ('Item #' + (idx + 1)), price: it.price, qty: ssCartQty[idx] });
      });

      const existingCount = allSelfServiceOrders.filter(o => o.merchantId === activeSelfServiceMerchant.merchantId).length;
      const tokenNumber = existingCount + 1;
      // 3-Digit Secret Pickup PIN (100-999) to prevent counter fraud
      const pickupPin = String(Math.floor(100 + Math.random() * 900));
      const custName = (document.getElementById("ssCustNameInp")?.value || (typeof userProfile !== "undefined" && userProfile.name) || "Customer").trim();
      const txnRef = (document.getElementById("ssTxnRefInp")?.value || "").trim();

      await addDoc(collection(db, "self_service_orders"), {
        merchantId: activeSelfServiceMerchant.merchantId,
        merchantName: activeSelfServiceMerchant.name,
        customerId: deviceId,
        customerName: custName,
        tokenNumber,
        pickupPin,
        items: orderedItems,
        totalAmount: total,
        txnRef,
        status: "pending",
        createdAt: Date.now()
      });

      document.getElementById("ssQrPayBox").style.display = "none";
      const invBox = document.getElementById("ssGeneratedInvoiceBox");
      invBox.style.display = "block";
      invBox.innerHTML = `
        <div class="invoice-box" style="text-align:center;">
          <div style="font-size:12px;font-weight:bold;color:#16a34a;">✅ ORDER CONFIRMED — INVOICE</div>
          <div style="margin:8px 0;">
            Order Number:<br><span class="big-token-num">#${tokenNumber}</span>
          </div>
          <div style="margin:6px 0;">
            <span class="pickup-pin-pill" style="font-size:18px;padding:6px 14px;">🔐 Secret Pickup PIN: ${pickupPin}</span>
            <div style="font-size:11px;opacity:0.85;margin-top:4px;">Show this PIN at counter to collect your order safely!</div>
          </div>
          <div style="font-weight:bold;font-size:15px;margin-top:8px;">${activeSelfServiceMerchant.name}</div>
          <div style="text-align:left;margin:10px 0;font-size:13px;border-top:1px dashed #64748b;padding-top:8px;">
            ${orderedItems.map(i => `• ${i.name} × ${i.qty} = <strong>₹${i.price * i.qty}</strong>`).join("<br>")}
          </div>
          <div style="font-size:16px;font-weight:900;color:#16a34a;">Total Paid: ₹${total}</div>
        </div>
      `;
    };

    // 9) MERCHANT DASHBOARD (3-Role Picker, Noon "+" Cards, Delivery Toggle, Pickup PIN Orders, Staff, Free Shop QR Poster)
    window.selectMerchantInitialRole = (bizMode, reachMode) => {
      shopProfile.bizMode = bizMode;
      shopProfile.reachMode = reachMode;
      shopProfile.rolePicked = true;
      localStorage.setItem("shopProfile", JSON.stringify(shopProfile));
      activeMerchantSubTab = "setup";
      renderMerchantDashboard();
    };

    window.switchMerchantSubTab = (sub) => {
      activeMerchantSubTab = sub;
      renderMerchantDashboard();
    };

    window.toggleMerchantDelivery = async () => {
      shopProfile.deliveryAvailable = !shopProfile.deliveryAvailable;
      localStorage.setItem("shopProfile", JSON.stringify(shopProfile));
      await saveMerchantConfiguration(true);
      renderMerchantDashboard();
    };

    window.openAddEditNoonItemModal = (idx = -1) => {
      editingNoonItemIdx = idx;
      const items = shopProfile.menuItems || [];
      const existing = idx >= 0 ? items[idx] : null;
      tempNoonPhotoUrl = existing ? (existing.photoUrl || "") : "";
      document.getElementById("mItemModalTitle").innerText = existing ? "✏️ Edit Item & Price" : "➕ Add Shop Item";
      document.getElementById("mItemPhotoPreview").innerHTML = tempNoonPhotoUrl
        ? `<img src="${tempNoonPhotoUrl}" style="width:100%;height:100%;object-fit:cover;">`
        : `<span style="font-size:36px;">📷</span>`;
      document.getElementById("mItemPriceBox").value = existing ? existing.price : "";
      document.getElementById("mItemNameBox").value = existing ? (existing.name || "") : "";
      document.getElementById("mItemDeleteBtn").style.display = existing ? "block" : "none";
      if (existing && existing.category) document.getElementById("mItemCatBox").value = existing.category;

      document.getElementById("merchantItemModal").style.display = "block";
      setBottomBarVisible(false);
      pushSubScreenState("additem");
    };

    window.handleMerchantItemPhoto = async (inp) => {
      const f = inp.files && inp.files[0];
      if (!f) return;
      document.getElementById("mItemPhotoPreview").innerHTML = "<span style='font-size:12px;'>Uploading...</span>";
      const url = await uploadToCloudinary(f, "image");
      if (!url) return alert("Photo upload failed.");
      tempNoonPhotoUrl = url;
      document.getElementById("mItemPhotoPreview").innerHTML = `<img src="${url}" style="width:100%;height:100%;object-fit:cover;">`;
    };

    window.saveMerchantNoonItem = async () => {
      const price = parseFloat(document.getElementById("mItemPriceBox").value || "0");
      const name = (document.getElementById("mItemNameBox").value || "").trim();
      const category = document.getElementById("mItemCatBox").value;
      if (price <= 0) return alert("Please enter a valid Price (₹).");
      if (!Array.isArray(shopProfile.menuItems)) shopProfile.menuItems = [];

      const itemObj = { name, price, category, photoUrl: tempNoonPhotoUrl };
      if (editingNoonItemIdx >= 0) shopProfile.menuItems[editingNoonItemIdx] = itemObj;
      else shopProfile.menuItems.push(itemObj);

      localStorage.setItem("shopProfile", JSON.stringify(shopProfile));
      await saveMerchantConfiguration(true);
      document.getElementById("merchantItemModal").style.display = "none";
      setBottomBarVisible(true);
      renderMerchantDashboard();
    };

    window.deleteMerchantNoonItem = async () => {
      if (editingNoonItemIdx < 0 || !confirm("Delete this item?")) return;
      shopProfile.menuItems.splice(editingNoonItemIdx, 1);
      localStorage.setItem("shopProfile", JSON.stringify(shopProfile));
      await saveMerchantConfiguration(true);
      document.getElementById("merchantItemModal").style.display = "none";
      setBottomBarVisible(true);
      renderMerchantDashboard();
    };

    window.uploadMerchantQrCode = async () => {
      const f = document.getElementById("mQrFileInp")?.files[0];
      if (!f) return;
      const url = await uploadToCloudinary(f, "image");
      if (!url) return alert("QR upload failed.");
      shopProfile.qrCodeUrl = url;
      localStorage.setItem("shopProfile", JSON.stringify(shopProfile));
      await saveMerchantConfiguration(true);
      renderMerchantDashboard();
      alert("✅ Bank / UPI QR Code uploaded!");
    };

    window.addMerchantStaffEmail = async () => {
      const em = (document.getElementById("mStaffEmailInp")?.value || "").trim().toLowerCase();
      if (!em || !em.includes("@")) return alert("Enter valid Staff Email ID.");
      if (!Array.isArray(shopProfile.staffEmails)) shopProfile.staffEmails = [];
      if (!shopProfile.staffEmails.includes(em)) shopProfile.staffEmails.push(em);
      localStorage.setItem("shopProfile", JSON.stringify(shopProfile));
      await saveMerchantConfiguration(true);
      renderMerchantDashboard();
    };

    window.removeMerchantStaffEmail = async (idx) => {
      if (Array.isArray(shopProfile.staffEmails)) {
        shopProfile.staffEmails.splice(idx, 1);
        localStorage.setItem("shopProfile", JSON.stringify(shopProfile));
        await saveMerchantConfiguration(true);
        renderMerchantDashboard();
      }
    };

    // 100% FREE PRINTABLE SHOP QR POSTER GENERATOR (Downloads PNG directly to phone/PC)
    window.downloadShopQrPoster = async () => {
      const shopName = (shopProfile.name || "My SwiftCart Shop").trim();
      const baseUrl = location.origin + location.pathname;
      const shopUrl = `${baseUrl}?shop=${encodeURIComponent(deviceId)}`;

      const canvas = document.createElement("canvas");
      canvas.width = 720;
      canvas.height = 960;
      const ctx = canvas.getContext("2d");

      // Background & Header
      ctx.fillStyle = "#ffffff";
      ctx.fillRect(0, 0, 720, 960);
      ctx.fillStyle = "#1d4ed8";
      ctx.fillRect(0, 0, 720, 175);

      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 46px Arial";
      ctx.textAlign = "center";
      ctx.fillText(shopName.slice(0, 26), 360, 82);
      ctx.font = "bold 24px Arial";
      ctx.fillText("SwiftCart Digital Menu & Self-Service", 360, 134);

      // Draw Scannable QR Code in Center (100% Free)
      if (typeof QRCode !== "undefined" && QRCode.toCanvas) {
        const qrCanvas = document.createElement("canvas");
        await new Promise((resolve) => {
          QRCode.toCanvas(qrCanvas, shopUrl, { width: 420, margin: 2 }, () => resolve());
        });
        ctx.drawImage(qrCanvas, 150, 215, 420, 420);
      }

      // Hindi + English Shop Identity & Scan Instructions
      ctx.fillStyle = "#0f172a";
      ctx.font = "bold 30px Arial";
      ctx.fillText("यह हमारी दुकान की पहचान है", 360, 705);
      ctx.font = "bold 24px Arial";
      ctx.fillStyle = "#16a34a";
      ctx.fillText("मेनू देखने व ऑनलाइन ऑर्डर करने के लिए स्कैन करें", 360, 755);
      ctx.fillStyle = "#334155";
      ctx.font = "22px Arial";
      ctx.fillText("Scan to View Menu & Order Online (Skip Queue!)", 360, 810);

      // Border frame
      ctx.strokeStyle = "#1d4ed8";
      ctx.lineWidth = 14;
      ctx.strokeRect(18, 18, 684, 924);

      const link = document.createElement("a");
      link.download = `${shopName.replace(/[^a-zA-Z0-9]/g, "_")}_QR_Poster.png`;
      link.href = canvas.toDataURL("image/png");
      link.click();
    };

    window.toggleOrderCardDetails = (id) => {
      const el = document.getElementById(id);
      if (el) el.style.display = el.style.display === "none" ? "block" : "none";
    };

    window.updateSelfOrderStatus = async (orderId, newStatus) => {
      await updateDoc(doc(db, "self_service_orders", orderId), {
        status: newStatus,
        completedAt: newStatus === "completed" ? Date.now() : null
      });
    };

    window.saveMerchantConfiguration = async (silent = false) => {
      const name = (document.getElementById("mShopNameInp")?.value || shopProfile.name || "").trim();
      if (!name && !silent) return alert("Please enter your Shop / Hotel Name.");
      if (name) shopProfile.name = name;
      shopProfile.bizMode = document.getElementById("mBizModeSel")?.value || shopProfile.bizMode || "hotel_selfservice";
      shopProfile.reachMode = document.getElementById("mReachSel")?.value || shopProfile.reachMode || "local_3km";
      shopProfile.minOrderQty = (document.getElementById("mMinQtyInp")?.value || shopProfile.minOrderQty || "").trim();
      shopProfile.rolePicked = true;
      if (!shopProfile.shopLat && myLat) {
        shopProfile.shopLat = myLat;
        shopProfile.shopLng = myLng;
      }
      localStorage.setItem("shopProfile", JSON.stringify(shopProfile));

      await setDoc(doc(db, "merchants", deviceId), {
        merchantId: deviceId,
        name: shopProfile.name || "Local Shop",
        bizMode: shopProfile.bizMode,
        category: shopProfile.category || "Food",
        reachMode: shopProfile.reachMode,
        minOrderQty: shopProfile.minOrderQty || "",
        deliveryAvailable: !!shopProfile.deliveryAvailable,
        qrCodeUrl: shopProfile.qrCodeUrl || "",
        photoUrl: shopProfile.photoUrl || "",
        menuItems: shopProfile.menuItems || [],
        staffEmails: shopProfile.staffEmails || [],
        lat: shopProfile.shopLat || myLat || 0,
        lng: shopProfile.shopLng || myLng || 0,
        updatedAt: Date.now()
      }, { merge: true });

      if (!silent) {
        alert("✅ Shop Settings Saved!");
        renderMerchantDashboard();
      }
    };

    window.renderMerchantDashboard = () => {
      const mv = document.getElementById("merchantView");
      if (!mv) return;
      const sp = typeof shopProfile !== "undefined" ? shopProfile : {};
      const myEmail = (fbAuthInstance && fbAuthInstance.currentUser) ? (fbAuthInstance.currentUser.email || "").toLowerCase() : "";

      const staffEmployer = allMerchantsList.find(m => Array.isArray(m.staffEmails) && myEmail && m.staffEmails.includes(myEmail));
      const activeShopId = staffEmployer ? staffEmployer.merchantId : deviceId;
      const isStaffMode = !!staffEmployer && staffEmployer.merchantId !== deviceId;

      // First-time 3-Role Selector for new Merchants
      if (!isStaffMode && !sp.rolePicked && !sp.name) {
        mv.innerHTML = `
          <div class="box" style="text-align:center;margin-bottom:10px;">
            <strong style="font-size:17px;">🏪 Choose Your Business Type</strong>
            <div style="font-size:12px;opacity:0.8;margin-top:4px;">Select how you want to sell on SwiftCart (changeable anytime)</div>
          </div>
          <div class="role-pick-card" onclick="selectMerchantInitialRole('hotel_selfservice', 'local_3km')">
            <div style="font-size:34px;">🍽️</div>
            <div>
              <strong style="font-size:15px;">Hotel / Fast-Food / Tea Stall</strong>
              <div style="font-size:12px;opacity:0.8;">Self-Service QR Payment + Big Order Number + Secret Pickup PIN + Phone Ring</div>
            </div>
          </div>
          <div class="role-pick-card" onclick="selectMerchantInitialRole('shopping_grocery', 'local_3km')">
            <div style="font-size:34px;">🏪</div>
            <div>
              <strong style="font-size:15px;">Local Retail Shop (3 KM)</strong>
              <div style="font-size:12px;opacity:0.8;">Grocery, Fashion, Mobiles, Medical — Noon-style Photo &amp; Price Cards</div>
            </div>
          </div>
          <div class="role-pick-card" onclick="selectMerchantInitialRole('shopping_grocery', 'all_india_wholesaler')">
            <div style="font-size:34px;">🏭</div>
            <div>
              <strong style="font-size:15px;">Wholesaler / Factory (All-India)</strong>
              <div style="font-size:12px;opacity:0.8;">Show bulk items across all of India to shopkeepers &amp; buyers</div>
            </div>
          </div>
        `;
        return;
      }

      const myOrders = allSelfServiceOrders.filter(o => o.merchantId === activeShopId);
      const pendingOrders = myOrders.filter(o => o.status !== "completed");
      const closedOrders = myOrders.filter(o => o.status === "completed");
      const items = sp.menuItems || [];

      mv.innerHTML = `
        <div class="box" style="margin-bottom:8px;">
          <strong style="font-size:18px;display:block;">🏪 ${isStaffMode ? staffEmployer.name + " (Staff)" : (sp.name || "Your Shop")}</strong>
          <div style="display:flex;justify-content:space-between;align-items:center;margin-top:6px;">
            <span style="font-size:11px;opacity:0.82;">${sp.bizMode === 'hotel_selfservice' ? '🍽️ Self-Service Hotel' : (sp.reachMode === 'all_india_wholesaler' ? '🇮🇳 All-India Wholesaler' : '🏪 Local Shop (3 KM)')}</span>
            ${!isStaffMode ? `
              <button type="button" onclick="toggleMerchantDelivery()" style="width:auto;margin:0;padding:5px 11px;border-radius:20px;font-size:11px;font-weight:bold;background:${sp.deliveryAvailable ? '#16a34a' : '#475569'};color:#fff;">
                🚚 Delivery Available: ${sp.deliveryAvailable ? 'ON' : 'OFF'}
              </button>
            ` : ""}
          </div>
        </div>

        <div class="m-subtabs">
          ${!isStaffMode ? `<button type="button" class="m-tab-btn ${activeMerchantSubTab === 'catalog' ? 'active' : ''}" onclick="switchMerchantSubTab('catalog')">🛍️ Items (${items.length})</button>` : ""}
          <button type="button" class="m-tab-btn ${activeMerchantSubTab === 'pending' ? 'active' : ''}" onclick="switchMerchantSubTab('pending')">⏳ Pending (${pendingOrders.length})</button>
          <button type="button" class="m-tab-btn ${activeMerchantSubTab === 'closed' ? 'active' : ''}" onclick="switchMerchantSubTab('closed')">✅ Closed (${closedOrders.length})</button>
          ${!isStaffMode ? `<button type="button" class="m-tab-btn ${activeMerchantSubTab === 'setup' ? 'active' : ''}" onclick="switchMerchantSubTab('setup')">⚙️ QR &amp; Staff</button>` : ""}
        </div>
        <div id="merchantBodySlot"></div>
      `;

      const slot = document.getElementById("merchantBodySlot");
      const effectiveTab = isStaffMode && (activeMerchantSubTab === "catalog" || activeMerchantSubTab === "setup") ? "pending" : activeMerchantSubTab;

      if (effectiveTab === "catalog") {
        slot.innerHTML = `
          <div class="noon-square-grid">
            <div class="noon-sq-card noon-add-plus-card" onclick="openAddEditNoonItemModal(-1)">
              <div style="font-size:40px;color:#2563eb;font-weight:bold;">+</div>
              <div style="font-weight:bold;font-size:13px;margin-top:4px;">Add Item Photo</div>
              <div style="font-size:10px;opacity:0.75;">Camera / Gallery + ₹ Price</div>
            </div>
            ${items.map((it, idx) => `
              <div class="noon-sq-card" onclick="openAddEditNoonItemModal(${idx})">
                <div class="noon-sq-img-box">
                  ${it.photoUrl ? `<img src="${it.photoUrl}" loading="lazy">` : `<span style="font-size:40px;">📦</span>`}
                  <span style="position:absolute;top:6px;right:6px;background:rgba(15,23,42,0.82);color:#fff;padding:3px 7px;border-radius:6px;font-size:11px;">✏️ Edit</span>
                </div>
                <div class="noon-sq-info">
                  <div class="noon-sq-price">₹${it.price}</div>
                  ${it.name ? `<div class="noon-sq-name">${it.name}</div>` : `<div class="noon-sq-name" style="opacity:0.6;">Tap ✏️ to edit</div>`}
                </div>
              </div>
            `).join("")}
          </div>
        `;
      } else if (effectiveTab === "pending") {
        slot.innerHTML = pendingOrders.length === 0
          ? `<div class="box" style="text-align:center;padding:18px;">🔔 No pending orders right now. When a customer orders, your phone will ring!</div>`
          : pendingOrders.map(o => `
            <div class="token-card" onclick="toggleOrderCardDetails('ord_det_${o.id}')">
              <div style="display:flex;justify-content:space-between;align-items:center;">
                <div>
                  <span class="big-token-num">#${o.tokenNumber}</span>
                  <strong style="font-size:15px;margin-left:8px;">${o.customerName || "Customer"}</strong>
                  <div><span class="pickup-pin-pill">🔐 Verify PIN: ${o.pickupPin || '---'}</span></div>
                </div>
                <div style="text-align:right;">
                  <div style="font-weight:900;font-size:16px;color:#16a34a;">₹${o.totalAmount}</div>
                  <div style="font-size:11px;color:${o.status === 'ready' ? '#22c55e' : '#f59e0b'};font-weight:bold;">
                    ${o.status === 'ready' ? '📦 READY' : '🍳 PACKING'}
                  </div>
                </div>
              </div>
              <div id="ord_det_${o.id}" style="display:none;margin-top:8px;padding-top:8px;border-top:1px dashed rgba(148,163,184,0.4);" onclick="event.stopPropagation()">
                <div style="font-size:13px;margin-bottom:6px;">${(o.items || []).map(i => `• ${i.name || 'Item'} × ${i.qty} = <strong>₹${i.price * i.qty}</strong>`).join("<br>")}</div>
                <div style="font-size:11px;color:#f59e0b;margin-bottom:8px;">⚠️ Write only <strong>#${o.tokenNumber}</strong> on packet. Ask customer for PIN <strong>${o.pickupPin || '---'}</strong> at pickup!</div>
                <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
                  <button type="button" onclick="updateSelfOrderStatus('${o.id}', 'ready')" style="margin:0;padding:8px;background:#f59e0b;color:#fff;font-weight:bold;border-radius:8px;font-size:12px;">📦 Done (Packed)</button>
                  <button type="button" onclick="updateSelfOrderStatus('${o.id}', 'completed')" style="margin:0;padding:8px;background:#16a34a;color:#fff;font-weight:bold;border-radius:8px;font-size:12px;">✅ Complete &amp; Close</button>
                </div>
              </div>
            </div>
          `).join("");
      } else if (effectiveTab === "closed") {
        slot.innerHTML = closedOrders.length === 0
          ? `<div class="box">No closed orders yet.</div>`
          : closedOrders.map(o => {
            const dt = new Date(o.completedAt || o.createdAt || Date.now()).toLocaleString();
            return `<div class="token-card" onclick="toggleOrderCardDetails('cls_det_${o.id}')">
              <div style="display:flex;justify-content:space-between;align-items:center;">
                <div><strong>Order #${o.tokenNumber}</strong> (PIN: ${o.pickupPin || '---'}) • ${o.customerName || "Customer"}<div style="font-size:11px;opacity:0.75;">🕒 ${dt}</div></div>
                <div style="font-weight:bold;color:#16a34a;">₹${o.totalAmount} ✅</div>
              </div>
              <div id="cls_det_${o.id}" style="display:none;margin-top:8px;padding-top:8px;border-top:1px dashed rgba(148,163,184,0.4);font-size:12px;">
                ${(o.items || []).map(i => `• ${i.name || 'Item'} × ${i.qty} = ₹${i.price * i.qty}`).join("<br>")}
              </div>
            </div>`;
          }).join("");
      } else {
        const staffList = sp.staffEmails || [];
        slot.innerHTML = `
          <div class="box">
            <div style="font-weight:bold;font-size:14px;margin-bottom:6px;">🏪 Shop Role &amp; Visibility</div>
            <select id="mBizModeSel" style="margin-bottom:6px;">
              <option value="hotel_selfservice" ${sp.bizMode === 'hotel_selfservice' ? 'selected' : ''}>🍽️ Hotel / Fast-Food Self-Service (QR + Token + PIN)</option>
              <option value="shopping_grocery" ${sp.bizMode === 'shopping_grocery' ? 'selected' : ''}>🛒 Retail Shop (Grocery, Fashion, Mobiles)</option>
            </select>
            <input type="text" id="mShopNameInp" value="${sp.name || ''}" placeholder="Shop / Hotel Name" style="margin-bottom:6px;">
            <select id="mReachSel" style="margin-bottom:6px;">
              <option value="local_3km" ${sp.reachMode !== 'all_india_wholesaler' ? 'selected' : ''}>📍 Local Shop (3 KM Area Only)</option>
              <option value="all_india_wholesaler" ${sp.reachMode === 'all_india_wholesaler' ? 'selected' : ''}>🇮🇳 Wholesaler (Show Across All-India)</option>
            </select>
            <input type="text" id="mMinQtyInp" value="${sp.minOrderQty || ''}" placeholder="Min Order Qty (For Wholesalers, e.g. 10 pcs)" style="margin-bottom:8px;">

            <div style="font-weight:bold;font-size:13px;margin:6px 0 4px 0;">📲 Bank / UPI QR Code Screenshot (For Payments)</div>
            <input type="file" id="mQrFileInp" accept="image/*" onchange="uploadMerchantQrCode()" style="margin-bottom:6px;">
            ${sp.qrCodeUrl ? `<img src="${sp.qrCodeUrl}" style="width:120px;height:120px;object-fit:contain;border-radius:8px;border:1px solid #475569;display:block;margin:6px 0;">` : ""}
            <button type="button" onclick="saveMerchantConfiguration()" style="background:#16a34a;color:#fff;font-weight:bold;padding:10px;border-radius:8px;">💾 Save Shop &amp; QR Settings</button>
          </div>

          <div class="box" style="border-left:4px solid #2563eb;">
            <div style="font-weight:bold;font-size:14px;margin-bottom:4px;">🖼️ Free Printable Shop QR Poster</div>
            <div style="font-size:11px;opacity:0.85;margin-bottom:8px;">Print &amp; stick on your wall/counter — customers scan to jump directly into your Shop Menu! (100% Free)</div>
            <button type="button" onclick="downloadShopQrPoster()" style="background:#2563eb;color:#fff;font-weight:bold;padding:10px;border-radius:8px;">⬇️ Download Shop QR Poster (PNG)</button>
          </div>

          <div class="box">
            <div style="font-weight:bold;font-size:14px;margin-bottom:4px;">👥 Paytm-Style Staff Access</div>
            <div style="font-size:11px;opacity:0.8;margin-bottom:8px;">Added staff get order ringtones and can pack/complete orders even when you are away (cannot edit prices or QR).</div>
            <div style="display:flex;gap:6px;margin-bottom:8px;">
              <input type="email" id="mStaffEmailInp" placeholder="Staff Email ID" style="margin:0;flex:1;">
              <button type="button" onclick="addMerchantStaffEmail()" style="width:auto;margin:0;padding:0 12px;background:#2563eb;color:#fff;font-weight:bold;border-radius:8px;">+ Add</button>
            </div>
            ${staffList.map((em, i) => `
              <div style="display:flex;justify-content:space-between;align-items:center;padding:5px 0;border-bottom:1px solid rgba(148,163,184,0.2);font-size:12px;">
                <span>👤 ${em}</span>
                <button type="button" onclick="removeMerchantStaffEmail(${i})" style="width:auto;margin:0;padding:2px 8px;background:#ef4444;color:#fff;border-radius:6px;font-size:11px;">✖</button>
              </div>
            `).join("")}
          </div>
        `;
      }
    };

    // 10) 5-Tap Admin Panel (Wholesaler Approve/Block + Post Moderation)
    window.openSwiftAdminPanel = () => {
      const modal = document.getElementById("swiftAdminModal");
      const stats = document.getElementById("adminStatsGrid");
      const wList = document.getElementById("adminWholesalersList");
      const pList = document.getElementById("adminPostsList");
      if (!modal) return;

      const wholesalers = allMerchantsList.filter(m => m.reachMode === "all_india_wholesaler");
      stats.innerHTML = `
        <div class="box" style="text-align:center;"><strong>${allPosts.length}</strong><br><small>Total Posts</small></div>
        <div class="box" style="text-align:center;"><strong>${allMerchantsList.length}</strong><br><small>Merchants</small></div>
        <div class="box" style="text-align:center;"><strong>${wholesalers.length}</strong><br><small>Wholesalers</small></div>
        <div class="box" style="text-align:center;"><strong>${allSelfServiceOrders.length}</strong><br><small>Orders</small></div>
      `;

      wList.innerHTML = wholesalers.length === 0
        ? `<div class="box" style="font-size:12px;">No All-India wholesalers registered yet.</div>`
        : wholesalers.map(w => `
          <div class="box" style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
            <div style="font-size:12px;"><strong>${w.name}</strong><br><small>${w.wholesalerBlocked ? '🚫 Blocked' : '✅ Active All-India'}</small></div>
            <button type="button" onclick="adminToggleWholesaler('${w.merchantId}', ${!w.wholesalerBlocked})" style="width:auto;margin:0;padding:5px 10px;background:${w.wholesalerBlocked ? '#16a34a' : '#ef4444'};color:#fff;border-radius:6px;font-size:11px;">
              ${w.wholesalerBlocked ? 'Approve' : 'Block'}
            </button>
          </div>
        `).join("");

      pList.innerHTML = allPosts.slice(0, 25).map(p => `
        <div class="box" style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
          <div style="font-size:12px;flex:1;"><strong>${p.name || 'User'}:</strong> ${(p.text || 'Photo').slice(0, 45)}</div>
          <button type="button" onclick="adminDeletePost('${p.id}')" style="width:auto;margin:0;padding:4px 8px;background:#ef4444;color:#fff;border-radius:6px;font-size:11px;">Delete</button>
        </div>
      `).join("");

      modal.style.display = "block";
      setBottomBarVisible(false);
      pushSubScreenState("admin");
    };

    window.adminToggleWholesaler = async (merchantId, blockFlag) => {
      await setDoc(doc(db, "merchants", merchantId), { wholesalerBlocked: blockFlag }, { merge: true });
      setTimeout(openSwiftAdminPanel, 350);
    };

    window.adminDeletePost = async (pid) => {
      if (!confirm("Admin: Delete this post permanently?")) return;
      await deleteDoc(doc(db, "posts", pid));
      setTimeout(openSwiftAdminPanel, 350);
    };

    // Include ALL modals in Native Mobile Back Handler
    const _prevCloseModalsM = typeof closeAnyOpenModal === "function" ? closeAnyOpenModal : null;
    closeAnyOpenModal = function() {
      for (const id of ["swiftAdminModal", "selfServiceOrderModal", "merchantItemModal", "shopStorefrontModal"]) {
        const el = document.getElementById(id);
        if (el && el.style.display && el.style.display !== "none") {
          el.style.display = "none";
          // Only restore bottom bar if no underlying modal is still open
          const stillOpen = ["shopStorefrontModal", "threeLinesSettingsModal"].some(oid => {
            const oel = document.getElementById(oid);
            return oel && oel.style.display && oel.style.display !== "none";
          });
          if (!stillOpen) setBottomBarVisible(true);
          return true;
        }
      }
      return _prevCloseModalsM ? _prevCloseModalsM() : false;
    };

    // Real-time Firestore Listeners + Deep-Link QR Scan Auto-Open (?shop=...)
    try {
      onSnapshot(collection(db, "merchants"), (snap) => {
        allMerchantsList = snap.docs.map(d => ({ id: d.id, ...d.data() }));
        if (document.getElementById("shopsView")?.style.display !== "none") renderCustomerShopsMarketplace();

        // If customer arrived by scanning a Shop QR Poster, open that Shop Menu directly!
        if (!deepLinkHandled) {
          const shopParam = new URLSearchParams(location.search).get("shop");
          if (shopParam && allMerchantsList.some(m => m.merchantId === shopParam)) {
            deepLinkHandled = true;
            setTimeout(() => openShopStorefront(shopParam), 300);
          }
        }
      });

      onSnapshot(collection(db, "self_service_orders"), (snap) => {
        const list = snap.docs.map(d => ({ id: d.id, ...d.data() }));
        const myEmail = (fbAuthInstance && fbAuthInstance.currentUser) ? (fbAuthInstance.currentUser.email || "").toLowerCase() : "";
        const staffEmp = allMerchantsList.find(m => Array.isArray(m.staffEmails) && myEmail && m.staffEmails.includes(myEmail));
        const watchShopId = staffEmp ? staffEmp.merchantId : deviceId;

        if (initialOrdersLoaded) {
          list.forEach(o => {
            if (o.merchantId === watchShopId && o.status !== "completed" && !knownPendingOrderIds.has(o.id)) {
              ringMerchantOrderBell();
            }
          });
        }
        list.forEach(o => {
          if (o.merchantId === watchShopId && o.status !== "completed") knownPendingOrderIds.add(o.id);
        });
        initialOrdersLoaded = true;
        allSelfServiceOrders = list.sort((a, b) => (b.createdAt || 0) - (a.createdAt || 0));
        if (document.getElementById("merchantView")?.style.display !== "none") renderMerchantDashboard();
        if (document.getElementById("customerOrdersBanner")) renderCustomerActiveInvoices();
      });
    } catch (e) {}

    setTimeout(() => {
      buildSwiftTopHeader();
      updateFloatingCallVisibility();
      if (typeof renderFacebookUserProfile === "function") renderFacebookUserProfile();
    }, 1150);

    // Initialize everything cleanly""".replace("__FB_VER__", fb_ver)

if "FINAL MASTER SWIFTCART SYSTEM" not in s:
    if "    // Initialize everything cleanly" in s:
        s = s.replace("    // Initialize everything cleanly", master_js, 1)
    else:
        s = s.replace("</script>", master_js + "\n  </script>", 1)

open(p, "w", encoding="utf-8").write(s)
print("FINAL MASTER SWIFTCART PATCH + LOGO + PRIVACY POLICY DONE!")