p = "index.html"
s = open(p, encoding="utf-8").read()

# 1) Upgrade mini-avatar to a proper 38x38 Facebook-style Circle Avatar
s = s.replace(
    ".mini-avatar { width: 24px; height: 24px; border-radius: 50%; object-fit: cover; vertical-align: middle; margin-right: 6px; }",
    ".mini-avatar { width: 38px; height: 38px; border-radius: 50%; object-fit: cover; border: 1.5px solid #1877f2; flex-shrink: 0; background: #e7f3ff; display: inline-flex; align-items: center; justify-content: center; font-weight: bold; color: #1877f2; font-size: 16px; } .author-wrap { display: inline-flex; align-items: center; gap: 8px; }"
)

# 2) Use live profile avatar from allUsersMap (so old posts also show latest profile photo!) + fallback circle
old_author_html = """<strong><span class="user-link" onclick="openPublicProfile('${p.deviceId || ''}', '${safeName}')">${p.avatarUrl ? `<img src="${p.avatarUrl}" class="mini-avatar">` : ''}${p.name}</span> <span class="badge">${p.type}</span>${getFriendBtnHTML(p.deviceId, p.name)}</strong>"""

new_author_html = """<div class="author-wrap"><span class="user-link" style="display:inline-flex;align-items:center;gap:8px;" onclick="openPublicProfile('${p.deviceId || ''}', '${safeName}')">${(allUsersMap[p.deviceId]?.avatarUrl || p.avatarUrl) ? `<img src="${allUsersMap[p.deviceId]?.avatarUrl || p.avatarUrl}" class="mini-avatar">` : `<span class="mini-avatar">${(p.name || 'U')[0].toUpperCase()}</span>`}<div><div style="font-weight:bold;line-height:1.2;">${p.name} <span class="badge">${p.type}</span>${(userProfile.name && p.name.toLowerCase() === userProfile.name.toLowerCase()) ? '' : getFriendBtnHTML(p.deviceId, p.name)}</div><div class="post-time" style="margin:2px 0 0 0;">🕒 ${timeStr}</div></div></span></div>"""

s = s.replace(old_author_html, new_author_html)

# Remove duplicate time line below header since time is now neatly under the name (just like Facebook!)
s = s.replace('            <div class="post-time">🕒 ${timeStr}</div>\n', '')

# Also re-render posts when users collection updates so avatars appear immediately
s = s.replace(
    "      snap.forEach(d => { allUsersMap[d.id] = d.data(); });\n    });",
    "      snap.forEach(d => { allUsersMap[d.id] = d.data(); });\n      renderPosts();\n    });"
)

open(p, "w", encoding="utf-8").write(s)
print("CIRCLE AVATAR UPDATED OK!")