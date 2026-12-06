p = "index.html"
s = open(p, encoding="utf-8").read()

old_fields = """          <div style="font-size:11px;color:#666;margin-bottom:6px;">Shop Photo (Optional — uses Profile photo if blank)</div>
          <input type="text" id="myShopName" placeholder="🏪 Shop Name (e.g. Ansari Kirana)">
          <input type="text" id="myShopCat" placeholder="📦 Category (e.g. Grocery, Mobile, Medical)">
          <input type="text" id="myShopAddr" placeholder="📍 Address / Timing (Optional)">
          <button type="button" style="background:#b26a00;" onclick="saveMyShop()">💾 Save My Shop</button>"""

new_fields = """          <div id="shopViewCard" style="display:none;margin-top:6px;">
            <div id="dispShopName" style="font-size:16px;font-weight:bold;color:#b26a00;"></div>
            <div id="dispShopCat" style="font-size:13px;color:#555;margin-top:2px;"></div>
            <div id="dispShopAddr" style="font-size:12px;color:#777;margin-top:2px;"></div>
            <button type="button" style="width:auto;margin-top:10px;padding:6px 14px;background:#fff;color:#b26a00;border:1px solid #ff9800;font-size:12px;" onclick="editMyShop()">✏️ Edit Shop Details</button>
          </div>
          <div id="shopEditFields">
            <div style="font-size:11px;color:#666;margin-bottom:6px;">Shop Photo (Optional — uses Profile photo if blank)</div>
            <input type="text" id="myShopName" placeholder="🏪 Shop Name (e.g. Ansari Kirana)">
            <input type="text" id="myShopCat" placeholder="📦 Category (e.g. Grocery, Mobile, Medical)">
            <input type="text" id="myShopAddr" placeholder="📍 Address / Timing (Optional)">
            <button type="button" style="background:#b26a00;" onclick="saveMyShop()">💾 Save My Shop</button>
          </div>"""

s = s.replace(old_fields, new_fields, 1)

old_load_end = '      if (shopProfile.addr) document.getElementById("myShopAddr").value = shopProfile.addr;\n    }'
new_load_end = """      if (shopProfile.addr) document.getElementById("myShopAddr").value = shopProfile.addr;
      if (shopProfile.name) {
        document.getElementById("dispShopName").innerText = "🏪 " + shopProfile.name;
        document.getElementById("dispShopCat").innerText = shopProfile.cat ? "📦 " + shopProfile.cat : "";
        document.getElementById("dispShopAddr").innerText = shopProfile.addr ? "📍 " + shopProfile.addr : "";
        document.getElementById("shopViewCard").style.display = "block";
        document.getElementById("shopEditFields").style.display = "none";
      } else {
        document.getElementById("shopViewCard").style.display = "none";
        document.getElementById("shopEditFields").style.display = "block";
      }
    }

    window.editMyShop = () => {
      document.getElementById("shopViewCard").style.display = "none";
      document.getElementById("shopEditFields").style.display = "block";
    };"""

s = s.replace(old_load_end, new_load_end, 1)

open(p, "w", encoding="utf-8").write(s)
print("MY SHOP EDIT VIEW FIXED OK!")