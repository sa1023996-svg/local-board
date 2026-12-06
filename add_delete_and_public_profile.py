p = "index.html"
s = open(p, encoding="utf-8").read()

# 1) Import deleteDoc from Firestore
s = s.replace("doc, updateDoc, increment, arrayUnion, where, setDoc }", "doc, updateDoc, deleteDoc, increment, arrayUnion, where, setDoc }")

# 2) Add CSS for clickable names & Delete button
old_css = ".msg-them { background: #e4e6eb; color: #111; align-self: flex-start; }"
new_css = old_css + """
    .user-link { cursor: pointer; color: #1877f2; }
    .user-link:hover { text-decoration: underline; }
    .del-btn { background: #ffe6e6; color: #d93025; border: none; border-radius: 6px; padding: 4px 8px; font-size: 11px; width: auto; margin: 0; cursor: pointer; }"""
s = s.replace(old_css, new_css)

# 3) Add Public Profile View Modal/Section inside container
old_friends_view = '    <!-- Friends & Private Chat View -->'
public_profile_html = """    <!-- Public Profile View (When tapping any user's name) -->
    <div id="publicProfileView" style="display:none;">
      <button type="button" style="width:auto;margin:0 0 10px 0;padding:6px 12px;background:#e4e6eb;color:#111;font-size:13px;" onclick="closePublicProfile()">⬅️ Back to Home</button>
      <div class="profile-card">
        <div class="cover-box" style="height:120px;">
          <img id="pubCoverImg" src="" style="display:none;">
        </div>
        <div class="avatar-wrap">
          <img id="pubAvatarImg" src="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='85'>👤</text></svg>">
        </div>
        <div class="profile-info">
          <h2 id="pubName">User</h2>
          <div class="profile-role" id="pubRole">Local Member</div>
          <div id="pubActionArea" style="margin:8px 0;"></div>
          <div class="glance-box" id="pubGlanceBox"></div>
        </div>
      </div>
      <div class="date-divider"><span>📝 Posts by this member</span></div>
      <div id="pubPostsFeed"></div>
    </div>

    <!-- Friends & Private Chat View -->"""
s = s.replace(old_friends_view, public_profile_html)

# 4) Make post author names clickable to open their Public Profile
old_author = "<strong>${p.avatarUrl ? `<img src=\"${p.avatarUrl}\" class=\"mini-avatar\">` : ''}${p.name} <span class=\"badge\">${p.type}</span>"
new_author = "<strong><span class=\"user-link\" onclick=\"openPublicProfile('${p.deviceId || ''}', '${p.name.replace(/'/g, '')}')\">${p.avatarUrl ? `<img src=\"${p.avatarUrl}\" class=\"mini-avatar\">` : ''}${p.name}</span> <span class=\"badge\">${p.type}</span>"
s = s.replace(old_author, new_author)

# 5) Add Delete Button in My Posts + Sync Profile to Firestore + Public Profile Functions
old_save_prof = """      localStorage.setItem("localUserProfile", JSON.stringify(userProfile));
      loadProfileUI();
      document.getElementById("editProfileForm").style.display = "none";
    };"""

new_save_prof = """      localStorage.setItem("localUserProfile", JSON.stringify(userProfile));
      loadProfileUI();
      document.getElementById("editProfileForm").style.display = "none";
      await setDoc(doc(db, "users", deviceId), { ...userProfile, deviceId, updatedAt: Date.now() }, { merge: true });
    };"""
s = s.replace(old_save_prof, new_save_prof)

old_pic_save = """        localStorage.setItem("localUserProfile", JSON.stringify(userProfile));
        loadProfileUI();
      }"""
new_pic_save = """        localStorage.setItem("localUserProfile", JSON.stringify(userProfile));
        loadProfileUI();
        await setDoc(doc(db, "users", deviceId), { ...userProfile, deviceId, updatedAt: Date.now() }, { merge: true });
      }"""
s = s.replace(old_pic_save, new_pic_save)

old_my_posts = """        return `<div class="post">
          <div class="post-header"><strong>${p.name} <span class="badge">${p.type}</span></strong><span>🕒 ${timeStr}</span></div>"""
new_my_posts = """        return `<div class="post">
          <div class="post-header"><strong>${p.name} <span class="badge">${p.type}</span></strong><div><span style="margin-right:8px;">🕒 ${timeStr}</span><button type="button" class="del-btn" onclick="deleteMyPost('${p.id}')">🗑️ Delete</button></div></div>"""
s = s.replace(old_my_posts, new_my_posts)

old_switch_fn = """    window.switchTab = (tab) => {
      document.getElementById("homeView").style.display = (tab === "home") ? "block" : "none";
      document.getElementById("friendsView").style.display = (tab === "friends") ? "block" : "none";
      document.getElementById("profileView").style.display = (tab === "profile") ? "block" : "none";"""

new_switch_fn = """    window.deleteMyPost = async (postId) => {
      if (!confirm("Delete this post permanently?")) return;
      await deleteDoc(doc(db, "posts", postId));
    };

    let allUsersMap = {};
    onSnapshot(collection(db, "users"), (snap) => {
      allUsersMap = {};
      snap.forEach(d => { allUsersMap[d.id] = d.data(); });
    });

    window.openPublicProfile = (targetId, fallbackName) => {
      if (targetId === deviceId) return switchTab("profile");
      document.getElementById("homeView").style.display = "none";
      document.getElementById("friendsView").style.display = "none";
      document.getElementById("profileView").style.display = "none";
      document.getElementById("publicProfileView").style.display = "block";

      const u = allUsersMap[targetId] || {};
      const displayName = u.name || fallbackName || "Local Member";
      document.getElementById("pubName").innerText = displayName;
      document.getElementById("pubRole").innerText = u.role || "Local Member";

      const cImg = document.getElementById("pubCoverImg");
      if (u.coverUrl) { cImg.src = u.coverUrl; cImg.style.display = "block"; }
      else { cImg.style.display = "none"; }

      document.getElementById("pubAvatarImg").src = u.avatarUrl || "data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='85'>👤</text></svg>";
      document.getElementById("pubActionArea").innerHTML = targetId ? getFriendBtnHTML(targetId, displayName) : "";

      let gHtml = "<strong>At a glance</strong><br>";
      if (u.lives) gHtml += `📍 Lives in <b>${u.lives}</b><br>`;
      if (u.from) gHtml += `🏠 From <b>${u.from}</b><br>`;
      if (u.born) gHtml += `🎂 Born <b>${u.born}</b><br>`;
      if (u.work) gHtml += `💼 Works at <b>${u.work}</b><br>`;
      if (!u.lives && !u.from && !u.born && !u.work) gHtml += "<span style='color:#888;'>No additional details shared yet.</span>";
      document.getElementById("pubGlanceBox").innerHTML = gHtml;

      const userPosts = allPosts.filter(p => (targetId && p.deviceId === targetId) || p.name.toLowerCase() === displayName.toLowerCase());
      document.getElementById("pubPostsFeed").innerHTML = userPosts.length === 0
        ? "<div class='box'>No posts yet.</div>"
        : userPosts.map(p => `<div class="post"><div class="post-time">🕒 ${new Date(p.createdAt).toLocaleString()}</div><div>${p.text || ""}</div>${p.imageUrl ? `<img src="${p.imageUrl}" class="post-img">` : ""}${p.audioUrl ? `<audio controls src="${p.audioUrl}" class="post-audio"></audio>` : ""}</div>`).join("");
    };

    window.closePublicProfile = () => {
      document.getElementById("publicProfileView").style.display = "none";
      switchTab("home");
    };

    window.switchTab = (tab) => {
      document.getElementById("publicProfileView").style.display = "none";
      document.getElementById("homeView").style.display = (tab === "home") ? "block" : "none";
      document.getElementById("friendsView").style.display = (tab === "friends") ? "block" : "none";
      document.getElementById("profileView").style.display = (tab === "profile") ? "block" : "none";"""
s = s.replace(old_switch_fn, new_switch_fn)

open(p, "w", encoding="utf-8").write(s)
print("DELETE POST & PUBLIC PROFILE ADDED OK!")