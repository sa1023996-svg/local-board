p = "index.html"
s = open(p, encoding="utf-8").read()

s = s.replace(
    '<input type="text" id="userName" placeholder="Enter your name">',
    '<input type="hidden" id="userName">'
)

old_box = '      <!-- Create Post Box inside Profile -->\n      <div class="box">'
new_box = """      <!-- Create Post Button & Hidden Box inside Profile -->
      <button type="button" style="background:#1877f2;margin:0 0 12px 0;padding:10px;border-radius:8px;" onclick="toggleCreatePost()">➕ Create Post</button>
      <div class="box" id="createPostBox" style="display:none;">"""
s = s.replace(old_box, new_box)

old_toggle = '    window.toggleEditProfile = () => {'
new_toggle = """    window.toggleCreatePost = () => {
      const b = document.getElementById("createPostBox");
      b.style.display = (b.style.display === "block") ? "none" : "block";
    };

    window.toggleEditProfile = () => {"""
s = s.replace(old_toggle, new_toggle)

s = s.replace(
    '      alert("Posted! Check Home feed.");',
    '      document.getElementById("createPostBox").style.display = "none";\n      alert("Posted! Check Home feed.");'
)

open(p, "w", encoding="utf-8").write(s)
print("PROFILE UI CLEANED OK!")