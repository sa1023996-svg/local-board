p = "index.html"
s = open(p, encoding="utf-8").read()

# 1) Clean Personal Profile post box (remove shop dropdown & shop placeholder)
s = s.replace(
    '<input type="text" id="userName" placeholder="Enter your name or shop name">',
    '<input type="text" id="userName" placeholder="Enter your name">'
)
old_select = """        <select id="userType">
          <option value="Personal" id="optPersonal">👤 Personal</option>
          <option value="Business" id="optBusiness">🏪 Local Shop / Business</option>
        </select>"""
s = s.replace(old_select, '<input type="hidden" id="userType" value="Personal">')
s = s.replace('document.getElementById("userName").placeholder = t.namePh;\n', '')
s = s.replace('document.getElementById("optPersonal").innerText = t.personal;\n', '')
s = s.replace('document.getElementById("optBusiness").innerText = t.business;\n', '')

# 2) Add Shops / Local Market View HTML before My Profile View
shops_html = """    <!-- 3.5 SHOPS / LOCAL MARKET VIEW -->
    <div id="shopsView" style="display:none;">
      <div class="box" style="background:#fff8e6;border:1px solid #ffe082;">
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <div>
            <strong style="color:#b26a00;font-size:15px;">🏪 Local Shops & Offers (3 KM)</strong>
            <div style="font-size:12px;color:#666;">Nearby shops, groceries, services & deals</div>
          </div>
          <button type="button" style="width:auto;margin:0;padding:7px 12px;background:#ff9800;font-size:12px;" onclick="toggleShopForm()">➕ Post Offer</button>
        </div>

        <div id="shopPostForm" style="display:none;margin-top:12px;border-top:1px solid #ffe082;padding-top:10px;">
          <input type="text" id="shopName" placeholder="🏪 Shop / Business Name (e.g. Ansari Kirana)">
          <input type="text" id="shopCategory" placeholder="📦 Category (e.g. Grocery, Mobile, Medical, Food)">
          <textarea id="shopText" rows="2" placeholder="Write offer, item price, or shop timing..."></textarea>
          <div class="media-bar">
            <input type="file" id="shopPhotoInput" accept="image/*" style="display:none;" onchange="previewShopPhoto()">
            <button type="button" class="media-btn" onclick="document.getElementById('shopPhotoInput').click()">📷 Product Photo</button>
          </div>
          <div id="shopMediaStatus" class="media-status"></div>
          <button type="button" style="background:#ff9800;" onclick="sendShopPost()">🚀 Publish to Local Market</button>
        </div>
      </div>
      <div id="shopsFeed">Loading local shops...</div>
    </div>

    <!-- 4. MY PROFILE VIEW -->"""
s = s.replace("    <!-- 4. MY PROFILE VIEW -->", shops_html)

# 3) Add Shops button in Bottom Navigation Bar
old_nav_friends = """<button type="button" class="nav-btn" id="navFriends" onclick="switchTab('friends')">💬 Friends"""
new_nav_friends = """<button type="button" class="nav-btn" id="navShops" onclick="switchTab('shops')">🏪 Shops</button>
    <button type="button" class="nav-btn" id="navFriends" onclick="switchTab('friends')">💬 Friends"""
s = s.replace(old_nav_friends, new_nav_friends)

# 4) Update switchTab & renderPosts (keep Home for Personal, Shops for Business)
old_switch = """      document.getElementById("homeView").style.display = (tab === "home") ? "block" : "none";
      document.getElementById("friendsView").style.display = (tab === "friends") ? "block" : "none";
      document.getElementById("profileView").style.display = (tab === "profile") ? "block" : "none";
      document.getElementById("navHome").classList.toggle("active", tab === "home");
      document.getElementById("navFriends").classList.toggle("active", tab === "friends");
      document.getElementById("navProfile").classList.toggle("active", tab === "profile");"""

new_switch = """      document.getElementById("homeView").style.display = (tab === "home") ? "block" : "none";
      document.getElementById("shopsView").style.display = (tab === "shops") ? "block" : "none";
      document.getElementById("friendsView").style.display = (tab === "friends") ? "block" : "none";
      document.getElementById("profileView").style.display = (tab === "profile") ? "block" : "none";
      document.getElementById("navHome").classList.toggle("active", tab === "home");
      document.getElementById("navShops").classList.toggle("active", tab === "shops");
      document.getElementById("navFriends").classList.toggle("active", tab === "friends");
      document.getElementById("navProfile").classList.toggle("active", tab === "profile");
      if (tab === "shops") renderShops();"""
s = s.replace(old_switch, new_switch)

# Hide Business posts from Home feed so Home stays clean for people
s = s.replace("        if (dist > 3) return;\n", "        if (dist > 3 || p.type === 'Business') return;\n")

# 5) Add Shop Form & Shop Feed Rendering Logic
shop_js = """    window.toggleShopForm = () => {
      const f = document.getElementById("shopPostForm");
      f.style.display = (f.style.display === "block") ? "none" : "block";
    };

    window.previewShopPhoto = () => {
      const file = document.getElementById("shopPhotoInput").files[0];
      if (file) document.getElementById("shopMediaStatus").innerText = "✅ Photo selected: " + file.name;
    };

    window.sendShopPost = async () => {
      const name = document.getElementById("shopName").value.trim();
      const cat = document.getElementById("shopCategory").value.trim() || "Local Shop";
      const text = document.getElementById("shopText").value.trim();
      const photoFile = document.getElementById("shopPhotoInput").files[0];

      if (!myLat) return alert(translations[currentLang].locOff);
      if (!name) return alert("Please enter your Shop Name!");
      if (!text && !photoFile) return alert("Please write an offer or select a photo!");

      document.getElementById("shopMediaStatus").innerText = "⏳ Publishing shop offer...";
      let imageUrl = "";
      if (photoFile) imageUrl = await uploadToCloudinary(photoFile, "image");

      await addDoc(collection(db, "posts"), {
        name, type: "Business", category: cat, text, imageUrl, audioUrl: "",
        lat: myLat, lng: myLng, deviceId, avatarUrl: userProfile.avatarUrl || "",
        likes: 0, dislikes: 0, likedBy: [], dislikedBy: [], comments: [], createdAt: Date.now()
      });

      document.getElementById("shopText").value = "";
      document.getElementById("shopPhotoInput").value = "";
      document.getElementById("shopMediaStatus").innerText = "";
      document.getElementById("shopPostForm").style.display = "none";
      alert("Shop offer published!");
    };

    function renderShops() {
      const box = document.getElementById("shopsFeed");
      if (!box || !myLat) return;
      const shopPosts = allPosts.filter(p => p.type === "Business" && getDistanceKM(myLat, myLng, p.lat, p.lng) <= 3);
      if (shopPosts.length === 0) {
        box.innerHTML = "<div class='box'>No shop offers within 3 KM yet. Tap '➕ Post Offer' above to add your shop!</div>";
        return;
      }
      box.innerHTML = shopPosts.map(p => {
        const dist = getDistanceKM(myLat, myLng, p.lat, p.lng).toFixed(1);
        const safeName = (p.name || "Shop").replace(/'/g, "");
        return `<div class="post" style="border-left:4px solid #ff9800;">
          <div class="post-header">
            <div><strong style="font-size:15px;color:#b26a00;">🏪 ${p.name}</strong> <span class="badge" style="background:#fff3e0;color:#e65100;">${p.category || 'Shop'}</span>${getFriendBtnHTML(p.deviceId, safeName)}</div>
            <span>${dist} km</span>
          </div>
          <div style="margin-top:6px;">${p.text || ""}</div>
          ${p.imageUrl ? `<img src="${p.imageUrl}" class="post-img" loading="lazy">` : ""}
          <div class="actions">
            <button onclick="reactPost('${p.id}', 'likes')">👍 ${p.likes || 0}</button>
            <button onclick="openChatWith('${p.deviceId}', '${safeName}')">💬 Inquiry / Chat</button>
          </div>
        </div>`;
      }).join("");
    }

    // Initialize everything cleanly"""

s = s.replace("    // Initialize everything cleanly", shop_js)
s = s.replace("          renderPosts();\n          renderMyPosts();", "          renderPosts();\n          renderMyPosts();\n          renderShops();")

open(p, "w", encoding="utf-8").write(s)
print("SHOPS TAB ADDED OK!")