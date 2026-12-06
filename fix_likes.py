p = "index.html"
s = open(p, encoding="utf-8").read()

# 1) Add unique Device/User ID & smart toggle reaction logic
old_react = """    window.reactPost = async (id, field) => {
      await updateDoc(doc(db, "posts", id), { [field]: increment(1) });
    };"""

new_react = """    let deviceId = localStorage.getItem("localDeviceId");
    if (!deviceId) {
      deviceId = "dev_" + Math.random().toString(36).substr(2, 9) + "_" + Date.now();
      localStorage.setItem("localDeviceId", deviceId);
    }

    window.reactPost = async (id, field) => {
      const post = allPosts.find(item => item.id === id);
      if (!post) return;
      const likedBy = post.likedBy || [];
      const dislikedBy = post.dislikedBy || [];
      let newLikes = post.likes || 0;
      let newDislikes = post.dislikes || 0;
      let nextLikedBy = [...likedBy];
      let nextDislikedBy = [...dislikedBy];

      if (field === "likes") {
        if (nextLikedBy.includes(deviceId)) {
          nextLikedBy = nextLikedBy.filter(u => u !== deviceId);
          newLikes = Math.max(0, newLikes - 1);
        } else {
          nextLikedBy.push(deviceId);
          newLikes += 1;
          if (nextDislikedBy.includes(deviceId)) {
            nextDislikedBy = nextDislikedBy.filter(u => u !== deviceId);
            newDislikes = Math.max(0, newDislikes - 1);
          }
        }
      } else {
        if (nextDislikedBy.includes(deviceId)) {
          nextDislikedBy = nextDislikedBy.filter(u => u !== deviceId);
          newDislikes = Math.max(0, newDislikes - 1);
        } else {
          nextDislikedBy.push(deviceId);
          newDislikes += 1;
          if (nextLikedBy.includes(deviceId)) {
            nextLikedBy = nextLikedBy.filter(u => u !== deviceId);
            newLikes = Math.max(0, newLikes - 1);
          }
        }
      }

      await updateDoc(doc(db, "posts", id), {
        likes: newLikes,
        dislikes: newDislikes,
        likedBy: nextLikedBy,
        dislikedBy: nextDislikedBy
      });
    };"""

s = s.replace(old_react, new_react)

# 2) Highlight active Like/Dislike button for current user
old_btns = """              <button onclick="reactPost('${p.id}', 'likes')">👍 ${p.likes}</button>
              <button onclick="reactPost('${p.id}', 'dislikes')">👎 ${p.dislikes}</button>"""

new_btns = """              <button style="${(p.likedBy || []).includes(deviceId) ? 'background:#d0e6ff;color:#1877f2;font-weight:bold;' : ''}" onclick="reactPost('${p.id}', 'likes')">👍 ${p.likes}</button>
              <button style="${(p.dislikedBy || []).includes(deviceId) ? 'background:#ffd6d6;color:#d93025;font-weight:bold;' : ''}" onclick="reactPost('${p.id}', 'dislikes')">👎 ${p.dislikes}</button>"""

s = s.replace(old_btns, new_btns)

open(p, "w", encoding="utf-8").write(s)
print("SINGLE LIKE/DISLIKE SYSTEM OK!")