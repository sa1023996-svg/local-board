p = "index.html"
s = open(p, encoding="utf-8").read()

# 1) Make top blue header compact & slim
s = s.replace(
    ".header { background: #1877f2; color: white; padding: 15px; border-radius: 10px; text-align: center; margin-bottom: 12px; }",
    ".header { background: #1877f2; color: white; padding: 8px 12px; border-radius: 8px; text-align: center; margin-bottom: 10px; } .header h2 { font-size: 16px; } #locStatus { font-size: 11px; margin-top: 2px; }"
)

# 2) Extract Post Box from Home View and move it into Profile View (right above My Posts)
start_marker = '    <div class="box">\n      <input type="text" id="userName"'
end_marker = '      <button id="uiPostBtn" onclick="sendPost()">Post</button>\n    </div>\n'

idx1 = s.find(start_marker)
idx2 = s.find(end_marker)

if idx1 != -1 and idx2 != -1:
    idx2 += len(end_marker)
    post_box_html = s[idx1:idx2]
    # Remove from Home View
    s = s[:idx1] + s[idx2:]
    # Insert into Profile View right before My Posts divider
    s = s.replace('      <div class="date-divider"><span>📝 My Posts</span></div>', post_box_html + '\n      <div class="date-divider"><span>📝 My Posts</span></div>')

open(p, "w", encoding="utf-8").write(s)
print("HOME & PROFILE LAYOUT UPDATED OK!")