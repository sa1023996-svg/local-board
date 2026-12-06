import re

p = "index.html"
s = open(p, encoding="utf-8").read()

# 1) Add Noon-style CSS for Category Grid & 2-Column Product Cards
noon_css = """
    .cat-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-bottom: 12px; }
    .cat-item { background: #fff; border: 1.5px solid #ffe082; border-radius: 10px; padding: 8px 4px; text-align: center; cursor: pointer; font-size: 11px; font-weight: bold; color: #444; }
    .cat-item.active { background: #fff3cd; border-color: #ff9800; color: #b26a00; }
    .cat-ico { font-size: 20px; display: block; margin-bottom: 3px; }
    .noon-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }
    .noon-card { background: #fff; border-radius: 10px; border: 1px solid #e5e7eb; overflow: hidden; display: flex; flex-direction: column; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
    .noon-img-wrap { position: relative; width: 100%; height: 135px; background: #f8f9fa; display: flex; align-items: center; justify-content: center; }
    .noon-img { width: 100%; height: 100%; object-fit: cover; }
    .noon-badge { position: absolute; top: 6px; left: 6px; background: #1e293b; color: #fff; font-size: 10px; padding: 2px 6px; border-radius: 4px; font-weight: bold; }
    .noon-body { padding: 8px; display: flex; flex-direction: column; flex: 1; }
    .noon-title { font-size: 12px; font-weight: 600; color: #111; line-height: 1.3; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; min-height: 31px; }
    .noon-price { display: inline-block; background: #e53935; color: #fff; font-size: 12px; font-weight: bold; padding: 2px 6px; border-radius: 4px; margin: 5px 0; width: fit-content; }
    .noon-shop { font-size: 10px; color: #666; margin-bottom: 6px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .noon-actions { display: flex; gap: 4px; margin-top: auto; }
    .noon-actions button { flex: 1; padding: 5px 2px; font-size: 11px; margin: 0; border-radius: 6px; }
"""
if ".noon-grid" not in s:
    s = s.replace("</style>", noon_css + "\n  </style>", 1)

# 2) Add Category Grid HTML right above shopsFeed
cat_html = """      <div class="cat-grid" id="shopCatGrid">
        <div class="cat-item active" onclick="filterShopCat('All', this)"><span class="cat-ico">🛍️</span>All</div>
        <div class="cat-item" onclick="filterShopCat('Grocery', this)"><span class="cat-ico">🥦</span>Grocery</div>
        <div class="cat-item" onclick="filterShopCat('Fashion', this)"><span class="cat-ico">👕</span>Fashion</div>
        <div class="cat-item" onclick="filterShopCat('Mobiles', this)"><span class="cat-ico">📱</span>Mobiles</div>
        <div class="cat-item" onclick="filterShopCat('Food', this)"><span class="cat-ico">🍔</span>Food</div>
        <div class="cat-item" onclick="filterShopCat('Medical', this)"><span class="cat-ico">💊</span>Medical</div>
        <div class="cat-item" onclick="filterShopCat('Electronics', this)"><span class="cat-ico">🎧</span>Electronics</div>
        <div class="cat-item" onclick="filterShopCat('Services', this)"><span class="cat-ico">🛠️</span>Services</div>
      </div>
      <div id="shopsFeed">"""
if 'id="shopCatGrid"' not in s:
    s = s.replace('<div id="shopsFeed">', cat_html, 1)

# 3) Smart AI Category Detector in sendShopPost
s = s.replace(
    'const cat = document.getElementById("shopCategory").value.trim() || "Local Shop";',
    'const cat = detectSmartCategory(document.getElementById("shopText").value, document.getElementById("shopCategory").value.trim());'
)

# 4) Replace renderShops with Noon-style 2-column card renderer + AI helper
new_render = """    let selectedShopCat = "All";

    function detectSmartCategory(text, manualCat) {
      const t = ((text || "") + " " + (manualCat || "")).toLowerCase();
      if (/kirana|grocery|atta|rice|dal|oil|sabzi|milk|aloo|pyaz|sugar|tea|raashan/.test(t)) return "Grocery";
      if (/kapda|shirt|jeans|kurti|saree|shoes|suit|dress|fashion|cloth|garment/.test(t)) return "Fashion";
      if (/mobile|phone|iphone|samsung|charger|cover|sim|recharge|vivo|oppo|redmi/.test(t)) return "Mobiles";
      if (/food|biryani|pizza|burger|cake|sweets|mithai|hotel|chai|samosa|dosa|thali/.test(t)) return "Food";
      if (/medical|medicine|dawai|tablet|pharmacy|doctor|clinic|syrup/.test(t)) return "Medical";
      if (/tv|fridge|ac|fan|watch|earbud|headphone|laptop|speaker|electronic|bulb/.test(t)) return "Electronics";
      if (/repair|plumber|electrician|salon|barber|tailor|service|laundry|tuition/.test(t)) return "Services";
      return manualCat || "Local Shop";
    }

    function extractPrice(text) {
      if (!text) return "";
      const m = text.match(/(?:₹|rs\\.?|inr)\\s*(\\d[\\d,]*)|(\\d[\\d,]*)\\s*(?:₹|rs\\.?|rupees|rupaye|\\/-)/i);
      return m ? "₹" + (m[1] || m[2]) : "";
    }

    window.filterShopCat = (cat, el) => {
      selectedShopCat = cat;
      document.querySelectorAll("#shopCatGrid .cat-item").forEach(x => x.classList.remove("active"));
      if (el) el.classList.add("active");
      renderShops();
    };

    function renderShops() {
      const box = document.getElementById("shopsFeed");
      if (!box || !myLat) return;
      let shopPosts = allPosts.filter(p => p.type === "Business" && getDistanceKM(myLat, myLng, p.lat, p.lng) <= 3);
      if (selectedShopCat !== "All") {
        shopPosts = shopPosts.filter(p => detectSmartCategory(p.text, p.category) === selectedShopCat);
      }
      if (shopPosts.length === 0) {
        box.innerHTML = "<div class='box'>No items in <b>" + selectedShopCat + "</b> within 3 KM yet.</div>";
        return;
      }
      box.innerHTML = "<div class='noon-grid'>" + shopPosts.map(p => {
        const dist = getDistanceKM(myLat, myLng, p.lat, p.lng).toFixed(1);
        const safeName = (p.name || "Shop").replace(/'/g, "");
        const smartCat = detectSmartCategory(p.text, p.category);
        const priceTag = extractPrice(p.text);
        return `<div class="noon-card">
          <div class="noon-img-wrap">
            ${p.imageUrl ? `<img src="${p.imageUrl}" class="noon-img" loading="lazy">` : `<span style="font-size:40px;">🛍️</span>`}
            <span class="noon-badge">${smartCat}</span>
          </div>
          <div class="noon-body">
            <div class="noon-title">${p.text || p.name}</div>
            ${priceTag ? `<div class="noon-price">${priceTag}</div>` : ""}
            <div class="noon-shop">🏪 ${p.name} • ${dist} km</div>
            <div class="noon-actions">
              <button style="background:#f1f5f9;color:#333;" onclick="reactPost('${p.id}', 'likes')">👍 ${p.likes || 0}</button>
              <button style="background:#ff9800;color:#fff;" onclick="openChatWith('${p.deviceId}', '${safeName}')">💬 Chat</button>
            </div>
          </div>
        </div>`;
      }).join("") + "</div>";
    }"""

s = re.sub(r'    function renderShops\(\) \{[\s\S]*?\n    \}', new_render, s, count=1)

open(p, "w", encoding="utf-8").write(s)
print("NOON STYLE SHOPS UPGRADED OK!")