p = "index.html"
s = open(p, encoding="utf-8").read()

# Fix ReferenceError: move isRecording declaration before applyLang() call
s = s.replace("    let isRecording = false, mediaRecorder = null, audioChunks = [], recordedBlob = null;\n", "")
s = s.replace("    let openComments = {};", "    let openComments = {};\n    let isRecording = false, mediaRecorder = null, audioChunks = [], recordedBlob = null;")

open(p, "w", encoding="utf-8").write(s)
print("FIXED ORDER OK!")