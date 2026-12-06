p = "index.html"
s = open(p, encoding="utf-8").read()

# 1) Add CSS for Dynamic Spec Rows & Product Detail Popup Modal
extra_css = """
    .spec-row { display: flex; gap: 5px; margin-bottom: 6px; align-items: center; }
    .spec-row input { margin: 0; padding: 7px; font-size: 12px; }
    .spec-del { width: 32px !important; margin: 0 !important; padding: 7px 0 !important; background: #ef4444 !important; color: #fff; font-size: 12px; flex-shrink: 0; }
    .prod-modal { display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.65); z-index: 9999; overflow-y: auto; padding: 14px; }
    .prod-modal-card { background: #fff; max-width: 480px; margin: 16px auto; border-radius: 14px; overflow: hidden; box-shadow: 0 10px 25px rgba(0,0,0,0.3); }
    .prod-spec-list { background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 8px 10px; margin: 10px 0; }
    .prod-spec-item { display: flex; justify-content: space-between; font-size: 13px; padding: 5px 0; border-bottom: 1px dashed #cbd5e1; }
    .prod-spec-item:last-child { border-bottom: none; }
"""
if ".prod-modal" not in s:
    s = s.replace("</style>", extra_css + "\n  </style>", 1)

# 2) Add Price Input + Contacts-style "+ Add Detail" Section in Shop Post Form
old_ta = '<textarea id="shopText" rows="2" placeholder="Write offer, item price, or shop timing..."></textarea>'
new_ta = """<textarea id="shopText" rows="2" placeholder="Product name & short description..."></textarea>
          <input type="text" id="shopPrice" placeholder="💰 Price (Optional, e.g. 250)">
          <div style="background:#fff;border:1px solid #ffe082;border-radius:8px;padding:8px;margin-bottom:8px;">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
              <span style="font-size:12px;font-weight:bold;color:#b26a00;">📋 Extra Details / Features (Optional)</span>
              <button type="button" style="width:auto;margin:0;padding:4px 10px;background:#1877f2;font-size:11px;" onclick="addSpecRow()">➕ Add Detail</button>
            </div>
            <div id="shopSpecsContainer"></div>
          </div>"""
s = s.replace(old_ta, new_ta, 1)

# 3) Add Product Detail Modal HTML before </body>
modal_html = """  <!-- PRODUCT DETAIL MODAL -->
  <div id="prodDetailModal" class="prod-modal" onclick="if(event.target===this) closeProductDetail()">
    <div class="prod-modal-card">
      <div style="position:relative;background:#f1f5f9;text-align:center;">
        <img id="pdImg" src="" style="width:100%;max-height:300px;object-fit:contain;display:none;">
        <div id="pdNoImg" style="padding:45px;font-size:50px;display:none;">🛍️</div>
        <button type="button" onclick="closeProductDetail()" style="position:absolute;top:10px;right:10px;width:34px;height:34px;margin:0;padding:0;border-radius:50%;background:rgba(0,0,0,0.65);color:#fff;font-size:16px;">✖</button>
      </div>
      <div style="padding:14px;">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
          <span id="pdCat" class="badge" style="background:#1e293b;color:#fff;">Shop</span>
          <span id="pdDist" style="font-size:12px;color:#666;"></span>
        </div>
        <div id="pdTitle" style="font-size:16px;font-weight:bold;color:#111;line-height:1.35;"></div>
        <div id="pdPrice" class="noon-price" style="font-size:16px;padding:4px 10px;margin:8px 0;display:none;"></div>
        <div id="pdSpecsBox" class="prod-spec-list" style="display:none;"></div>
        <div id="pdShopInfo" style="font-size:13px;color:#444;padding:8px 0;border-top:1px solid #eee;"></div>
        <div style="display:flex;gap:8px;margin-top:8px;">
          <button type="button" id="pdChatBtn" style="flex:1;margin:0;background:#ff9800;color:#fff;">💬 Inquiry / Chat with Shop</button>
          <button type="button" onclick="closeProductDetail()" style="width:auto;margin:0;padding:10px 14px;background:#e2e8f0;color:#333;">Close</button>
        </div>
      </div>
    </div>
  </div>
</body>"""
if 'id="prodDetailModal"' not in s:
    s = s.replace("</body>", modal_html, 1)

# 4) Save Price & Dynamic Specs in sendShopPost
old_add = """      await addDoc(collection(db, "posts"), {
        name, type: "Business", category: cat, text, imageUrl, audioUrl: "",
        lat: myLat, lng: myLng, deviceId, avatarUrl: shopProfile.photoUrl || userProfile.avatarUrl || "",
        likes: 0, dislikes: 0, likedBy: [], dislikedBy: [], comments: [], createdAt: Date.now()
      });"""

new_add = """      const shopPriceVal = (document.getElementById("shopPrice")?.value || "").trim();
      const specs = [];
      document.querySelectorAll("#shopSpecsContainer .spec-row").forEach(row => {
        const k = row.querySelector(".spec-key").value.trim();
        const v = row.querySelector(".spec-val").value.trim();
        if (k || v) specs.push({ label: k || "Detail", value: v || "-" });
      });

      await addDoc(collection(db, "posts"), {
        name, type: "Business", category: cat, text, price: shopPriceVal, specs, imageUrl, audioUrl: "",
        lat: myLat, lng: myLng, deviceId, avatarUrl: shopProfile.photoUrl || userProfile.avatarUrl || "",
        likes: 0, dislikes: 0, likedBy: [], dislikedBy: [], comments: [], createdAt: Date.now()
      });
      if (document.getElementById("shopPrice")) document.getElementById("shopPrice").value = "";
      if (document.getElementById("shopSpecsContainer")) document.getElementById("shopSpecsContainer").innerHTML = "";"""
s = s.replace(old_add, new_add, 1)

# 5) Make Noon Card Photo & Title clickable + show Price from price field
s = s.replace(
    'const priceTag = extractPrice(p.text);',
    'const priceTag = p.price ? ("₹" + String(p.price).replace(/[₹]/g, "")) : extractPrice(p.text);'
)
s = s.replace(
    '<div class="noon-img-wrap">',
    '<div class="noon-img-wrap" style="cursor:pointer;" onclick="openProductDetail(\'${p.id}\')">'
)
s = s.replace(
    '<div class="noon-title">${p.text || p.name}</div>',
    '<div class="noon-title" style="cursor:pointer;" onclick="openProductDetail(\'${p.id}\')">${p.text || p.name}</div>'
)

# 6) Add JS functions for "+ Add Detail" rows and Product Detail Modal
detail_js = """    // --- DYNAMIC "+ ADD DETAIL" & PRODUCT DETAIL POPUP ---
    window.addSpecRow = () => {
      const box = document.getElementById("shopSpecsContainer");
      const row = document.createElement("div");
      row.className = "spec-row";
      row.innerHTML = `
        <input type="text" class="spec-key" placeholder="Type (e.g. Taste, Size, Phone)" style="flex:1;">
        <input type="text" class="spec-val" placeholder="Detail (e.g. Sweet, XL, 98xxx)" style="flex:1.2;">
        <button type="button" class="spec-del" onclick="this.parentElement.remove()">✖</button>
      `;
      box.appendChild(row);
    };

    window.openProductDetail = (postId) => {
      const p = allPosts.find(x => x.id === postId);
      if (!p) return;
      const dist = myLat ? getDistanceKM(myLat, myLng, p.lat, p.lng).toFixed(1) + " km away" : "";
      const smartCat = detectSmartCategory(p.text, p.category);
      const priceTag = p.price ? ("₹" + String(p.price).replace(/[₹]/g, "")) : extractPrice(p.text);
      const safeName = (p.name || "Shop").replace(/'/g, "");

      const imgEl = document.getElementById("pdImg");
      const noImgEl = document.getElementById("pdNoImg");
      if (p.imageUrl) { imgEl.src = p.imageUrl; imgEl.style.display = "block"; noImgEl.style.display = "none"; }
      else { imgEl.style.display = "none"; noImgEl.style.display = "block"; }

      document.getElementById("pdCat").innerText = smartCat;
      document.getElementById("pdDist").innerText = dist;
      document.getElementById("pdTitle").innerText = p.text || p.name;

      const pEl = document.getElementById("pdPrice");
      if (priceTag) { pEl.innerText = priceTag; pEl.style.display = "inline-block"; }
      else { pEl.style.display = "none"; }

      const spBox = document.getElementById("pdSpecsBox");
      if (p.specs && p.specs.length > 0) {
        spBox.innerHTML = p.specs.map(sp => `<div class="prod-spec-item"><span style="color:#64748b;">${sp.label}</span><strong style="color:#1e293b;">${sp.value}</strong></div>`).join("");
        spBox.style.display = "block";
      } else {
        spBox.style.display = "none";
      }

      document.getElementById("pdShopInfo").innerHTML = `🏪 <strong>${p.name}</strong>`;
      document.getElementById("pdChatBtn").onclick = () => { closeProductDetail(); openChatWith(p.deviceId, safeName); };
      document.getElementById("prodDetailModal").style.display = "block";
    };

    window.closeProductDetail = () => {
      document.getElementById("prodDetailModal").style.display = "none";
    };

    // Initialize everything cleanly"""

if "window.addSpecRow" not in s:
    s = s.replace("    // Initialize everything cleanly", detail_js, 1)

open(p, "w", encoding="utf-8").write(s)
print("PRODUCT DETAILS & DYNAMIC + ROWS ADDED OK!")