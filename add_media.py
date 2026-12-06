p = "index.html"
s = open(p, encoding="utf-8").read()

# 1) Add CSS for Photo & Voice buttons and media preview
old_css = "#locStatus { font-size: 13px; margin-top: 5px; color: #ffe600; }"
new_css = old_css + """
    .media-bar { display: flex; gap: 8px; margin-top: 8px; align-items: center; }
    .media-btn { width: auto; margin: 0; padding: 7px 12px; background: #e7f3ff; color: #1877f2; border: 1px solid #b6d4fe; border-radius: 6px; font-size: 13px; font-weight: bold; cursor: pointer; }
    .media-btn.recording { background: #ffe6e6; color: #d93025; border-color: #f5c2c7; }
    .media-status { font-size: 12px; color: #555; margin-top: 6px; }
    .post-img { width: 100%; max-height: 320px; object-fit: cover; border-radius: 8px; margin-top: 8px; }
    .post-audio { width: 100%; margin-top: 8px; height: 36px; }"""
s = s.replace(old_css, new_css)

# 2) Add Photo & Voice UI inside post box
old_post_btn = '<button id="uiPostBtn" onclick="sendPost()">Post</button>'
new_post_btn = """<div class="media-bar">
        <input type="file" id="photoInput" accept="image/*" style="display:none;" onchange="previewPhoto()">
        <button type="button" class="media-btn" id="btnPhoto" onclick="document.getElementById('photoInput').click()">📷 Photo</button>
        <button type="button" class="media-btn" id="btnVoice" onclick="toggleRecord()">🎤 Voice</button>
      </div>
      <div id="mediaStatus" class="media-status"></div>
      <button id="uiPostBtn" onclick="sendPost()">Post</button>"""
s = s.replace(old_post_btn, new_post_btn)

# 3) Add multi-language labels for Photo & Voice
s = s.replace('sendBtn: "Send"', 'sendBtn: "Send", photoBtn: "📷 Photo", voiceBtn: "🎤 Voice", stopBtn: "⏹️ Stop", uploading: "⏳ Uploading media...", photoReady: "✅ Photo selected", voiceReady: "✅ Voice recorded"')
s = s.replace('sendBtn: "भेजें"', 'sendBtn: "भेजें", photoBtn: "📷 फोटो", voiceBtn: "🎤 आवाज़", stopBtn: "⏹️ रोकें", uploading: "⏳ अपलोड हो रहा है...", photoReady: "✅ फोटो चुनी गई", voiceReady: "✅ आवाज़ रिकॉर्ड हो गई"')
s = s.replace('sendBtn: "পাঠান"', 'sendBtn: "পাঠান", photoBtn: "📷 ছবি", voiceBtn: "🎤 ভয়েস", stopBtn: "⏹️ থামুন", uploading: "⏳ আপলোড হচ্ছে...", photoReady: "✅ ছবি নির্বাচিত", voiceReady: "✅ ভয়েস রেকর্ড হয়েছে"')
s = s.replace('sendBtn: "بھیجیں"', 'sendBtn: "بھیجیں", photoBtn: "📷 تصویر", voiceBtn: "🎤 آواز", stopBtn: "⏹️ روکیں", uploading: "⏳ اپ لوڈ ہو رہا ہے...", photoReady: "✅ تصویر منتخب ہوگئی", voiceReady: "✅ آواز ریکارڈ ہوگئی"')
s = s.replace('sendBtn: "إرسال"', 'sendBtn: "إرسال", photoBtn: "📷 صورة", voiceBtn: "🎤 صوت", stopBtn: "⏹️ إيقاف", uploading: "⏳ جاري الرفع...", photoReady: "✅ تم اختيار الصورة", voiceReady: "✅ تم تسجيل الصوت"')

# 4) Update applyLang to translate Photo & Voice buttons
old_apply = 'document.getElementById("uiPostBtn").innerText = t.postBtn;'
new_apply = old_apply + """
      document.getElementById("btnPhoto").innerText = t.photoBtn;
      if (!isRecording) document.getElementById("btnVoice").innerText = t.voiceBtn;"""
s = s.replace(old_apply, new_apply)

# 5) Add Cloudinary Upload & Mic Recording Logic + Update sendPost
old_send_post = """    window.sendPost = async () => {
      const name = document.getElementById("userName").value.trim() || "Anonymous";
      const type = document.getElementById("userType").value;
      const text = document.getElementById("postText").value.trim();

      if (!myLat) return alert(translations[currentLang].locOff);
      if (!text) return;

      if (badWords.some(w => text.toLowerCase().includes(w))) {
        return alert(translations[currentLang].badWord);
      }

      await addDoc(collection(db, "posts"), {
        name, type, text, lat: myLat, lng: myLng,
        likes: 0, dislikes: 0, comments: [], createdAt: Date.now()
      });
      document.getElementById("postText").value = "";
    };"""

new_send_post = """    const CLOUD_NAME = "kn3t4erz";
    const UPLOAD_PRESET = "wgsd78sk";
    let isRecording = false, mediaRecorder = null, audioChunks = [], recordedBlob = null;

    window.previewPhoto = () => {
      const file = document.getElementById("photoInput").files[0];
      if (file) document.getElementById("mediaStatus").innerText = translations[currentLang].photoReady + ": " + file.name;
    };

    window.toggleRecord = async () => {
      const btn = document.getElementById("btnVoice");
      const t = translations[currentLang];
      if (!isRecording) {
        try {
          const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
          mediaRecorder = new MediaRecorder(stream);
          audioChunks = [];
          mediaRecorder.ondataavailable = e => audioChunks.push(e.data);
          mediaRecorder.onstop = () => {
            recordedBlob = new Blob(audioChunks, { type: "audio/webm" });
            document.getElementById("mediaStatus").innerText = t.voiceReady;
            stream.getTracks().forEach(track => track.stop());
          };
          mediaRecorder.start();
          isRecording = true;
          btn.innerText = t.stopBtn;
          btn.classList.add("recording");
        } catch (err) {
          alert("Please allow Microphone permission in browser!");
        }
      } else {
        mediaRecorder.stop();
        isRecording = false;
        btn.innerText = t.voiceBtn;
        btn.classList.remove("recording");
      }
    };

    async function uploadToCloudinary(fileOrBlob, resourceType) {
      const fd = new FormData();
      fd.append("file", fileOrBlob);
      fd.append("upload_preset", UPLOAD_PRESET);
      const res = await fetch(`https://api.cloudinary.com/v1_1/${CLOUD_NAME}/${resourceType}/upload`, { method: "POST", body: fd });
      const data = await res.json();
      return data.secure_url || "";
    }

    window.sendPost = async () => {
      const t = translations[currentLang];
      const name = document.getElementById("userName").value.trim() || "Anonymous";
      const type = document.getElementById("userType").value;
      const text = document.getElementById("postText").value.trim();
      const photoFile = document.getElementById("photoInput").files[0];

      if (!myLat) return alert(t.locOff);
      if (!text && !photoFile && !recordedBlob) return;
      if (text && badWords.some(w => text.toLowerCase().includes(w))) return alert(t.badWord);

      const postBtn = document.getElementById("uiPostBtn");
      postBtn.disabled = true;
      document.getElementById("mediaStatus").innerText = t.uploading;

      let imageUrl = "", audioUrl = "";
      if (photoFile) imageUrl = await uploadToCloudinary(photoFile, "image");
      if (recordedBlob) audioUrl = await uploadToCloudinary(recordedBlob, "video");

      await addDoc(collection(db, "posts"), {
        name, type, text, imageUrl, audioUrl, lat: myLat, lng: myLng,
        likes: 0, dislikes: 0, comments: [], createdAt: Date.now()
      });

      document.getElementById("postText").value = "";
      document.getElementById("photoInput").value = "";
      recordedBlob = null;
      document.getElementById("mediaStatus").innerText = "";
      postBtn.disabled = false;
    };"""

s = s.replace(old_send_post, new_send_post)

# 6) Display uploaded photo and audio inside each post
old_text_div = "<div>${p.text}</div>"
new_text_div = """<div>${p.text || ""}</div>
            ${p.imageUrl ? `<img src="${p.imageUrl}" class="post-img" loading="lazy">` : ""}
            ${p.audioUrl ? `<audio controls src="${p.audioUrl}" class="post-audio"></audio>` : ""}"""
s = s.replace(old_text_div, new_text_div)

open(p, "w", encoding="utf-8").write(s)
print("PHOTO & VOICE UPLOAD ADDED OK!")