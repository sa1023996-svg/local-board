p = "index.html"
s = open(p, encoding="utf-8").read()

# 1) Add Bottom Navigation & Facebook-style Profile CSS
old_css = ".post-audio { width: 100%; margin-top: 8px; height: 36px; }"
new_css = old_css + """
    body { padding-bottom: 70px; }
    .bottom-nav { position: fixed; bottom: 0; left: 0; right: 0; background: white; border-top: 1px solid #ddd; display: flex; justify-content: space-around; padding: 8px 0; z-index: 999; box-shadow: 0 -2px 5px rgba(0,0,0,0.06); }
    .nav-btn { background: none; border: none; color: #65676b; font-size: 14px; font-weight: bold; margin: 0; padding: 6px 20px; width: auto; cursor: pointer; }
    .nav-btn.active { color: #1877f2; border-bottom: 3px solid #1877f2; border-radius: 0; }
    .profile-card { background: white; border-radius: 10px; overflow: hidden; box-shadow: 0 2px 5px rgba(0,0,0,0.1); margin-bottom: 12px; }
    .cover-box { position: relative; height: 150px; background: linear-gradient(135deg, #1877f2, #00c6ff); }
    .cover-box img { width: 100%; height: 100%; object-fit: cover; }
    .cam-btn { position: absolute; right: 10px; bottom: 10px; background: rgba(0,0,0,0.65); color: white; border: none; border-radius: 50%; width: 34px; height: 34px; padding: 0; margin: 0; font-size: 16px; cursor: pointer; }
    .avatar-wrap { position: relative; width: 106px; height: 106px; margin: -53px auto 8px auto; }
    .avatar-wrap img { width: 100%; height: 100%; border-radius: 50%; object-fit: cover; border: 4px solid white; background: #e4e6eb; }
    .avatar-cam { position: absolute; right: 0; bottom: 2px; background: #e4e6eb; color: #111; border: 2px solid white; border-radius: 50%; width: 30px; height: 30px; padding: 0; margin: 0; font-size: 14px; cursor: pointer; }
    .profile-info { text-align: center; padding: 0 15px 15px 15px; }
    .profile-info h2 { margin: 4px 0; font-size: 20px; }
    .profile-role { color: #65676b; font-size: 14px; margin-bottom: 10px; }
    .glance-box { text-align: left; border-top: 1px solid #eee; padding-top: 10px; margin-top: 10px; font-size: 13px; color: #333; line-height: 1.8; }
    .edit-form { display: none; text-align: left; border-top: 1px solid #eee; padding-top: 10px; margin-top: 10px; }
    .mini-avatar { width: 26px; height: 26px; border-radius: 50%; object-fit: cover; vertical-align: middle; margin-right: 6px; }"""
s = s.replace(old_css, new_css)

# 2) Wrap existing feed in #homeView and add #profileView + Bottom Nav
s = s.replace('<div class="box">\n      <input type="text" id="userName"', '<div id="homeView">\n    <div class="box">\n      <input type="text" id="userName"')
old_feed_div = '<div id="feed">Loading posts...</div>\n  </div>'
new_feed_div = """<div id="feed">Loading posts...</div>
    </div>

    <!-- Profile View -->
    <div id="profileView" style="display:none;">
      <div class="profile-card">
        <div class="cover-box">
          <img id="coverImg" src="" style="display:none;">
          <input type="file" id="coverInput" accept="image/*" style="display:none;" onchange="uploadProfilePic('cover')">
          <button type="button" class="cam-btn" onclick="document.getElementById('coverInput').click()">📷</button>
        </div>
        <div class="avatar-wrap">
          <img id="avatarImg" src="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='85'>👤</text></svg>">
          <input type="file" id="avatarInput" accept="image/*" style="display:none;" onchange="uploadProfilePic('avatar')">
          <button type="button" class="avatar-cam" onclick="document.getElementById('avatarInput').click()">📷</button>
        </div>
        <div class="profile-info">
          <h2 id="profDisplayName">Your Name</h2>
          <div class="profile-role" id="profDisplayRole">Personal / Local Member</div>
          <button type="button" style="background:#e7f3ff;color:#1877f2;padding:7px;font-size:13px;" onclick="toggleEditProfile()">✏️ Edit Profile Details</button>

          <div class="glance-box" id="glanceBox"></div>

          <div class="edit-form" id="editProfileForm">
            <input type="text" id="pName" placeholder="Full Name">
            <input type="text" id="pRole" placeholder="Profession / Shop (e.g. Chef, Grocery Shop)">
            <input type="text" id="pLives" placeholder="📍 Lives in (City, State)">
            <input type="text" id="pFrom" placeholder="🏠 From (Hometown)">
            <input type="text" id="pBorn" placeholder="🎂 Born (e.g. January 1, 1998)">
            <input type="text" id="pWork" placeholder="💼 Works at">
            <button type="button" onclick="saveProfile()">💾 Save Profile</button>
          </div>
        </div>
      </div>
      <div class="date-divider"><span>📝 My Posts</span></div>
      <div id="myPostsFeed"></div>
    </div>
  </div>

  <div class="bottom-nav">
    <button type="button" class="nav-btn active" id="navHome" onclick="switchTab('home')">🏠 Home</button>
    <button type="button" class="nav-btn" id="navProfile" onclick="switchTab('profile')">👤 Profile</button>
  </div>"""
s = s.replace(old_feed_div, new_feed_div)

# 3) Add Profile Management, Tab Switching & My Posts Rendering Logic
old_render_call = "        renderPosts();\n      });\n    }"
new_render_call = """        renderPosts();
        renderMyPosts();
      });
    }

    let userProfile = JSON.parse(localStorage.getItem("localUserProfile") || "{}");

    function loadProfileUI() {
      if (userProfile.name) {
        document.getElementById("profDisplayName").innerText = userProfile.name;
        document.getElementById("userName").value = userProfile.name;
        document.getElementById("pName").value = userProfile.name;
      }
      if (userProfile.role) {
        document.getElementById("profDisplayRole").innerText = userProfile.role;
        document.getElementById("pRole").value = userProfile.role;
      }
      if (userProfile.coverUrl) {
        const cImg = document.getElementById("coverImg");
        cImg.src = userProfile.coverUrl;
        cImg.style.display = "block";
      }
      if (userProfile.avatarUrl) {
        document.getElementById("avatarImg").src = userProfile.avatarUrl;
      }
      document.getElementById("pLives").value = userProfile.lives || "";
      document.getElementById("pFrom").value = userProfile.from || "";
      document.getElementById("pBorn").value = userProfile.born || "";
      document.getElementById("pWork").value = userProfile.work || "";

      let gHtml = "<strong>At a glance</strong><br>";
      if (userProfile.lives) gHtml += `📍 Lives in <b>${userProfile.lives}</b><br>`;
      if (userProfile.from) gHtml += `🏠 From <b>${userProfile.from}</b><br>`;
      if (userProfile.born) gHtml += `🎂 Born <b>${userProfile.born}</b><br>`;
      if (userProfile.work) gHtml += `💼 Works at <b>${userProfile.work}</b><br>`;
      if (!userProfile.lives && !userProfile.from && !userProfile.born && !userProfile.work) {
        gHtml += "<span style='color:#888;'>Tap 'Edit Profile Details' to add your bio, city, and work info.</span>";
      }
      document.getElementById("glanceBox").innerHTML = gHtml;
    }

    window.switchTab = (tab) => {
      document.getElementById("homeView").style.display = (tab === "home") ? "block" : "none";
      document.getElementById("profileView").style.display = (tab === "profile") ? "block" : "none";
      document.getElementById("navHome").classList.toggle("active", tab === "home");
      document.getElementById("navProfile").classList.toggle("active", tab === "profile");
      if (tab === "profile") renderMyPosts();
    };

    window.toggleEditProfile = () => {
      const f = document.getElementById("editProfileForm");
      f.style.display = (f.style.display === "block") ? "none" : "block";
    };

    window.saveProfile = () => {
      userProfile.name = document.getElementById("pName").value.trim();
      userProfile.role = document.getElementById("pRole").value.trim();
      userProfile.lives = document.getElementById("pLives").value.trim();
      userProfile.from = document.getElementById("pFrom").value.trim();
      userProfile.born = document.getElementById("pBorn").value.trim();
      userProfile.work = document.getElementById("pWork").value.trim();
      localStorage.setItem("localUserProfile", JSON.stringify(userProfile));
      loadProfileUI();
      document.getElementById("editProfileForm").style.display = "none";
    };

    window.uploadProfilePic = async (kind) => {
      const input = document.getElementById(kind === "cover" ? "coverInput" : "avatarInput");
      const file = input.files[0];
      if (!file) return;
      const url = await uploadToCloudinary(file, "image");
      if (url) {
        if (kind === "cover") userProfile.coverUrl = url;
        else userProfile.avatarUrl = url;
        localStorage.setItem("localUserProfile", JSON.stringify(userProfile));
        loadProfileUI();
      }
    };

    function renderMyPosts() {
      const box = document.getElementById("myPostsFeed");
      if (!box) return;
      const myPosts = allPosts.filter(p => p.deviceId === deviceId || (userProfile.name && p.name.toLowerCase() === userProfile.name.toLowerCase()));
      if (myPosts.length === 0) {
        box.innerHTML = "<div class='box'>You haven't posted anything yet.</div>";
        return;
      }
      box.innerHTML = myPosts.map(p => {
        const timeStr = new Date(p.createdAt).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' });
        return `<div class="post">
          <div class="post-header"><strong>${p.name} <span class="badge">${p.type}</span></strong><span>🕒 ${timeStr}</span></div>
          <div>${p.text || ""}</div>
          ${p.imageUrl ? `<img src="${p.imageUrl}" class="post-img" loading="lazy">` : ""}
          ${p.audioUrl ? `<audio controls src="${p.audioUrl}" class="post-audio"></audio>` : ""}
          <div style="font-size:12px;color:#65676b;margin-top:8px;">👍 ${p.likes || 0} &nbsp; 👎 ${p.dislikes || 0} &nbsp; 💬 ${(p.comments || []).length}</div>
        </div>`;
      }).join("");
    }

    loadProfileUI();"""
s = s.replace(old_render_call, new_render_call)

# 4) Attach deviceId & avatarUrl when sending a new post
old_add_doc = """      await addDoc(collection(db, "posts"), {
        name, type, text, imageUrl, audioUrl, lat: myLat, lng: myLng,
        likes: 0, dislikes: 0, comments: [], createdAt: Date.now()
      });"""
new_add_doc = """      await addDoc(collection(db, "posts"), {
        name, type, text, imageUrl, audioUrl, lat: myLat, lng: myLng,
        deviceId, avatarUrl: userProfile.avatarUrl || "",
        likes: 0, dislikes: 0, comments: [], createdAt: Date.now()
      });"""
s = s.replace(old_add_doc, new_add_doc)

# 5) Show user's mini profile photo next to their name in Home feed
old_post_name = "<strong>${p.name} <span class=\"badge\">${p.type}</span></strong>"
new_post_name = "<strong>${p.avatarUrl ? `<img src=\"${p.avatarUrl}\" class=\"mini-avatar\">` : ''}${p.name} <span class=\"badge\">${p.type}</span></strong>"
s = s.replace(old_post_name, new_post_name)

open(p, "w", encoding="utf-8").write(s)
print("HOME & PROFILE TABS ADDED OK!")