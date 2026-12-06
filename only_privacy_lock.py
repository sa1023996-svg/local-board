p = "index.html"
s = open(p, encoding="utf-8").read()

# Agar pichla PIN lock button hai to hata de
s = s.replace('<button type="button" id="pinLockBtn" style="width:auto;margin:0;padding:6px 10px;background:#343a40;font-size:12px;" onclick="setupPinLock()">🔐 Set PIN Lock</button>', '')
s = s.replace('if (tab === "profile" && !checkPinAccess()) return;', '')
s = s.replace('if (!checkPinAccess()) return;', '')

# Agar Privacy Lock abhi nahi juda hai, to sirf wahi jode
if 'id="privacyBtn"' not in s:
    lock_bar = """    <!-- 4. MY PROFILE VIEW -->
    <div id="profileView" style="display:none;">
      <div class="box" style="display:flex;justify-content:flex-end;padding:8px 12px;background:#f0f2f5;margin-bottom:10px;">
        <button type="button" id="privacyBtn" style="width:auto;margin:0;padding:6px 12px;background:#28a745;font-size:12px;" onclick="togglePrivacyLock()">🌍 Profile: Public</button>
      </div>"""
    s = s.replace('    <!-- 4. MY PROFILE VIEW -->\n    <div id="profileView" style="display:none;">', lock_bar, 1)

    priv_js = """    // --- FACEBOOK-STYLE PRIVACY LOCK ---
    window.togglePrivacyLock = async () => {
      userProfile.isLocked = !userProfile.isLocked;
      localStorage.setItem("localUserProfile", JSON.stringify(userProfile));
      try { await setDoc(doc(db, "users", deviceId), { isLocked: userProfile.isLocked }, { merge: true }); } catch (e) {}
      const pBtn = document.getElementById("privacyBtn");
      if (pBtn) {
        pBtn.innerText = userProfile.isLocked ? "🔒 Profile: Locked" : "🌍 Profile: Public";
        pBtn.style.background = userProfile.isLocked ? "#dc3545" : "#28a745";
      }
      alert(userProfile.isLocked ? "🔒 Profile Locked!" : "🌍 Profile is now Public!");
    };

    const _origOpenPub = window.openPublicProfile;
    window.openPublicProfile = (uid, uname) => {
      if (uid && uid !== deviceId && allUsersMap[uid]?.isLocked) {
        return alert("🔒 " + (uname || "This user") + " has locked their profile.");
      }
      _origOpenPub(uid, uname);
    };

    // Initialize everything cleanly"""
    s = s.replace("    // Initialize everything cleanly", priv_js, 1)

open(p, "w", encoding="utf-8").write(s)
print("ONLY PRIVACY LOCK READY OK!")