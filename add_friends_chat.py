p = "index.html"
s = open(p, encoding="utf-8").read()

# 1) Add CSS for Friends & Private Chat
old_css = ".mini-avatar { width: 26px; height: 26px; border-radius: 50%; object-fit: cover; vertical-align: middle; margin-right: 6px; }"
new_css = old_css + """
    .add-friend-btn { background: #e7f3ff; color: #1877f2; border: 1px solid #b6d4fe; border-radius: 12px; padding: 2px 8px; font-size: 11px; margin-left: 6px; width: auto; display: inline-block; }
    .friend-card { background: white; padding: 12px; border-radius: 10px; margin-bottom: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); display: flex; justify-content: space-between; align-items: center; }
    .friend-card button { width: auto; margin: 0 0 0 6px; padding: 6px 12px; font-size: 12px; }
    .chat-box { background: white; border-radius: 10px; padding: 12px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }
    .chat-messages { height: 280px; overflow-y: auto; border: 1px solid #eee; border-radius: 8px; padding: 10px; margin: 10px 0; background: #f9fafb; display: flex; flex-direction: column; gap: 6px; }
    .msg-bubble { max-width: 75%; padding: 8px 12px; border-radius: 12px; font-size: 14px; word-wrap: break-word; }
    .msg-me { background: #1877f2; color: white; align-self: flex-end; }
    .msg-them { background: #e4e6eb; color: #111; align-self: flex-start; }"""
s = s.replace(old_css, new_css)

# 2) Import where and getDocs/setDoc from Firestore
s = s.replace(
    "doc, updateDoc, increment, arrayUnion }",
    "doc, updateDoc, increment, arrayUnion, where, setDoc }"
)

# 3) Add Friends View HTML & Navigation Tab
old_nav = """  <div class="bottom-nav">
    <button type="button" class="nav-btn active" id="navHome" onclick="switchTab('home')">🏠 Home</button>
    <button type="button" class="nav-btn" id="navProfile" onclick="switchTab('profile')">👤 Profile</button>
  </div>"""

new_nav = """    <!-- Friends & Private Chat View -->
    <div id="friendsView" style="display:none;">
      <div id="friendsListSection">
        <div class="date-divider"><span>📩 Friend Requests</span></div>
        <div id="incomingRequests">No pending requests.</div>
        <div class="date-divider"><span>🤝 My Friends (Tap to Chat)</span></div>
        <div id="myFriendsList">No friends yet. Add someone from Home feed!</div>
      </div>

      <div id="privateChatSection" class="chat-box" style="display:none;">
        <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #eee;padding-bottom:8px;">
          <strong id="chatPartnerName">Chat</strong>
          <button type="button" style="width:auto;margin:0;padding:5px 10px;background:#e4e6eb;color:#111;font-size:12px;" onclick="closeChat()">⬅️ Back</button>
        </div>
        <div id="chatMessages" class="chat-messages"></div>
        <div class="comment-form">
          <input type="text" id="chatInput" placeholder="Type a private message...">
          <button type="button" onclick="sendPrivateMsg()">Send</button>
        </div>
      </div>
    </div>
  </div>

  <div class="bottom-nav">
    <button type="button" class="nav-btn active" id="navHome" onclick="switchTab('home')">🏠 Home</button>
    <button type="button" class="nav-btn" id="navFriends" onclick="switchTab('friends')">💬 Friends <span id="reqBadge" style="background:#d93025;color:white;border-radius:10px;padding:1px 6px;font-size:11px;display:none;">0</span></button>
    <button type="button" class="nav-btn" id="navProfile" onclick="switchTab('profile')">👤 Profile</button>
  </div>"""

s = s.replace("  </div>\n\n  <div class=\"bottom-nav\">", new_nav.split("\n\n  <div class=\"bottom-nav\">")[0])
s = s.replace(old_nav, '  <div class="bottom-nav">' + new_nav.split('<div class="bottom-nav">')[1])

# 4) Add Add-Friend Button in Home Feed Posts
old_badge = '<span class="badge">${p.type}</span></strong>'
new_badge = '<span class="badge">${p.type}</span>${(p.deviceId && p.deviceId !== deviceId) ? getFriendBtnHTML(p.deviceId, p.name) : ""}</strong>'
s = s.replace(old_badge, new_badge)

# 5) Update switchTab and add Friend Request + 1-to-1 Chat Logic
old_switch = """    window.switchTab = (tab) => {
      document.getElementById("homeView").style.display = (tab === "home") ? "block" : "none";
      document.getElementById("profileView").style.display = (tab === "profile") ? "block" : "none";
      document.getElementById("navHome").classList.toggle("active", tab === "home");
      document.getElementById("navProfile").classList.toggle("active", tab === "profile");
      if (tab === "profile") renderMyPosts();
    };"""

new_switch = """    window.switchTab = (tab) => {
      document.getElementById("homeView").style.display = (tab === "home") ? "block" : "none";
      document.getElementById("friendsView").style.display = (tab === "friends") ? "block" : "none";
      document.getElementById("profileView").style.display = (tab === "profile") ? "block" : "none";
      document.getElementById("navHome").classList.toggle("active", tab === "home");
      document.getElementById("navFriends").classList.toggle("active", tab === "friends");
      document.getElementById("navProfile").classList.toggle("active", tab === "profile");
      if (tab === "profile") renderMyPosts();
      if (tab === "friends") { closeChat(); renderFriendsUI(); }
    };

    let allFriendDocs = [];
    let activeChatRoom = null;
    let unsubChat = null;

    function listenFriends() {
      onSnapshot(collection(db, "friends"), (snap) => {
        allFriendDocs = [];
        snap.forEach(d => allFriendDocs.push({ id: d.id, ...d.data() }));
        renderFriendsUI();
        renderPosts();
      });
    }
    listenFriends();

    function getFriendBtnHTML(targetId, targetName) {
      const rel = allFriendDocs.find(f =>
        (f.fromId === deviceId && f.toId === targetId) ||
        (f.fromId === targetId && f.toId === deviceId)
      );
      if (!rel) {
        return `<button type="button" class="add-friend-btn" onclick="sendFriendReq('${targetId}', '${targetName.replace(/'/g, "")}')">➕ Add</button>`;
      }
      if (rel.status === "pending") {
        return rel.fromId === deviceId
          ? `<span style="font-size:11px;color:#888;margin-left:6px;">⏳ Sent</span>`
          : `<button type="button" class="add-friend-btn" style="background:#d4edda;color:#155724;" onclick="acceptFriend('${rel.id}')">✅ Accept</button>`;
      }
      return `<button type="button" class="add-friend-btn" style="background:#e7f3ff;color:#1877f2;" onclick="openChatWith('${targetId}', '${targetName.replace(/'/g, "")}')">💬 Chat</button>`;
    }

    window.sendFriendReq = async (toId, toName) => {
      const myName = userProfile.name || document.getElementById("userName").value.trim() || "Member";
      const relId = [deviceId, toId].sort().join("_");
      await setDoc(doc(db, "friends", relId), {
        fromId: deviceId, fromName: myName,
        toId: toId, toName: toName,
        status: "pending", updatedAt: Date.now()
      });
      alert("Friend request sent to " + toName + "!");
    };

    window.acceptFriend = async (relId) => {
      await updateDoc(doc(db, "friends", relId), { status: "accepted", updatedAt: Date.now() });
    };

    window.rejectFriend = async (relId) => {
      await updateDoc(doc(db, "friends", relId), { status: "rejected", updatedAt: Date.now() });
    };

    function renderFriendsUI() {
      const incoming = allFriendDocs.filter(f => f.toId === deviceId && f.status === "pending");
      const accepted = allFriendDocs.filter(f => (f.fromId === deviceId || f.toId === deviceId) && f.status === "accepted");

      const badge = document.getElementById("reqBadge");
      if (incoming.length > 0) {
        badge.innerText = incoming.length;
        badge.style.display = "inline-block";
      } else {
        badge.style.display = "none";
      }

      const reqBox = document.getElementById("incomingRequests");
      reqBox.innerHTML = incoming.length === 0
        ? "<div class='box' style='font-size:13px;color:#666;'>No pending friend requests.</div>"
        : incoming.map(r => `
          <div class="friend-card">
            <div><strong>${r.fromName}</strong><br><span style="font-size:11px;color:#666;">Sent you a friend request</span></div>
            <div>
              <button style="background:#1877f2;" onclick="acceptFriend('${r.id}')">Accept</button>
              <button style="background:#e4e6eb;color:#111;" onclick="rejectFriend('${r.id}')">Reject</button>
            </div>
          </div>`).join("");

      const frBox = document.getElementById("myFriendsList");
      frBox.innerHTML = accepted.length === 0
        ? "<div class='box' style='font-size:13px;color:#666;'>No friends yet. Tap '➕ Add' on any post in Home feed!</div>"
        : accepted.map(f => {
          const otherId = f.fromId === deviceId ? f.toId : f.fromId;
          const otherName = f.fromId === deviceId ? f.toName : f.fromName;
          return `<div class="friend-card">
            <strong>👤 ${otherName}</strong>
            <button style="background:#1877f2;" onclick="openChatWith('${otherId}', '${otherName.replace(/'/g, "")}')">💬 Message</button>
          </div>`;
        }).join("");
    }

    window.openChatWith = (otherId, otherName) => {
      switchTab("friends");
      document.getElementById("friendsListSection").style.display = "none";
      document.getElementById("privateChatSection").style.display = "block";
      document.getElementById("chatPartnerName").innerText = "💬 " + otherName;
      activeChatRoom = [deviceId, otherId].sort().join("_");

      if (unsubChat) unsubChat();
      const q = query(collection(db, "chats", activeChatRoom, "messages"), orderBy("createdAt", "asc"));
      unsubChat = onSnapshot(q, (snap) => {
        const box = document.getElementById("chatMessages");
        box.innerHTML = "";
        snap.forEach(d => {
          const m = d.data();
          const cls = m.senderId === deviceId ? "msg-bubble msg-me" : "msg-bubble msg-them";
          box.innerHTML += `<div class="${cls}">${m.text}</div>`;
        });
        box.scrollTop = box.scrollHeight;
      });
    };

    window.closeChat = () => {
      if (unsubChat) { unsubChat(); unsubChat = null; }
      activeChatRoom = null;
      document.getElementById("privateChatSection").style.display = "none";
      document.getElementById("friendsListSection").style.display = "block";
    };

    window.sendPrivateMsg = async () => {
      const inp = document.getElementById("chatInput");
      const text = inp.value.trim();
      if (!text || !activeChatRoom) return;
      if (badWords.some(w => text.toLowerCase().includes(w))) return alert(translations[currentLang].badWord);
      inp.value = "";
      await addDoc(collection(db, "chats", activeChatRoom, "messages"), {
        senderId: deviceId, text, createdAt: Date.now()
      });
    };"""

s = s.replace(old_switch, new_switch)

open(p, "w", encoding="utf-8").write(s)
print("FRIEND REQUEST & PRIVATE CHAT ADDED OK!")