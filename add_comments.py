p = "index.html"
s = open(p, encoding="utf-8").read()

# 1) Add Comment CSS
old_css = ".actions button { width: auto; padding: 6px 12px; background: #f0f2f5; color: #333; font-size: 13px; }"
new_css = old_css + """
    .comments-section { margin-top: 10px; padding-top: 10px; border-top: 1px solid #eee; display: none; }
    .comment-item { background: #f7f8fa; padding: 8px 10px; border-radius: 8px; margin-bottom: 6px; font-size: 13px; }
    .comment-meta { font-size: 11px; color: #65676b; margin-bottom: 2px; display: flex; justify-content: space-between; }
    .comment-form { display: flex; gap: 6px; margin-top: 8px; }
    .comment-form input { margin-top: 0; padding: 8px; font-size: 13px; flex: 1; }
    .comment-form button { width: auto; margin-top: 0; padding: 8px 14px; font-size: 13px; }"""
s = s.replace(old_css, new_css)

# 2) Import arrayUnion
s = s.replace("doc, updateDoc, increment }", "doc, updateDoc, increment, arrayUnion }")

# 3) Add Comment translations
s = s.replace('badWord: "⚠️ Abusive or bad language is not allowed!"', 'badWord: "⚠️ Abusive or bad language is not allowed!", commentBtn: "Comment", commentPh: "Write a comment...", sendBtn: "Send"')
s = s.replace('badWord: "⚠️ गलत या अभद्र भाषा का उपयोग मना है!"', 'badWord: "⚠️ गलत या अभद्र भाषा का उपयोग मना है!", commentBtn: "कमेंट", commentPh: "कमेंट लिखें...", sendBtn: "भेजें"')
s = s.replace('badWord: "⚠️ খারাপ বা অশ্লীল ভাষা ব্যবহার নিষেধ!"', 'badWord: "⚠️ খারাপ বা অশ্লীল ভাষা ব্যবহার নিষেধ!", commentBtn: "কমেন্ট", commentPh: "কমেন্ট লিখুন...", sendBtn: "পাঠান"')
s = s.replace('badWord: "⚠️ گالی گلوچ یا غلط زبان کا استعمال منع ہے!"', 'badWord: "⚠️ گالی گلوچ یا غلط زبان کا استعمال منع ہے!", commentBtn: "تبصرہ", commentPh: "تبصرہ لکھیں...", sendBtn: "بھیجیں"')
s = s.replace('badWord: "⚠️ يمنع استخدام الألفاظ البذيئة!"', 'badWord: "⚠️ يمنع استخدام الألفاظ البذيئة!", commentBtn: "تعليق", commentPh: "اكتب تعليقاً...", sendBtn: "إرسال"')

# 4) Add comment functions
old_vars = "let allPosts = [];"
new_vars = """let allPosts = [];
    let openComments = {};
    window.toggleComments = (id) => {
      openComments[id] = !openComments[id];
      const box = document.getElementById(`cbox-${id}`);
      if (box) box.style.display = openComments[id] ? "block" : "none";
    };
    window.sendComment = async (id) => {
      const input = document.getElementById(`cinput-${id}`);
      const text = input.value.trim();
      if (!text) return;
      if (badWords.some(w => text.toLowerCase().includes(w))) return alert(translations[currentLang].badWord);
      const name = document.getElementById("userName").value.trim() || "Anonymous";
      openComments[id] = true;
      await updateDoc(doc(db, "posts", id), { comments: arrayUnion({ name, text, createdAt: Date.now() }) });
    };"""
s = s.replace(old_vars, new_vars)

# 5) Render comments inside each post
old_post_html = """            <div class="actions">
              <button onclick="reactPost('${p.id}', 'likes')">👍 ${p.likes}</button>
              <button onclick="reactPost('${p.id}', 'dislikes')">👎 ${p.dislikes}</button>
            </div>
          </div>`;"""

new_post_html = """            <div class="actions">
              <button onclick="reactPost('${p.id}', 'likes')">👍 ${p.likes}</button>
              <button onclick="reactPost('${p.id}', 'dislikes')">👎 ${p.dislikes}</button>
              <button onclick="toggleComments('${p.id}')">💬 ${t.commentBtn} (${(p.comments || []).length})</button>
            </div>
            <div class="comments-section" id="cbox-${p.id}" style="display:${openComments[p.id] ? 'block' : 'none'};">
              <div>${(p.comments || []).map(c => `<div class="comment-item"><div class="comment-meta"><strong>${c.name}</strong><span>${new Date(c.createdAt).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span></div><div>${c.text}</div></div>`).join("")}</div>
              <div class="comment-form">
                <input type="text" id="cinput-${p.id}" placeholder="${t.commentPh}">
                <button onclick="sendComment('${p.id}')">${t.sendBtn}</button>
              </div>
            </div>
          </div>`;"""
s = s.replace(old_post_html, new_post_html)

open(p, "w", encoding="utf-8").write(s)
print("COMMENTS ADDED OK!")