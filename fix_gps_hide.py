p = "index.html"
s = open(p, encoding="utf-8").read()

old_timer = 'setTimeout(() => { if (!myLat) locHelp.style.display = "block"; }, 2500);'
new_timer = """setInterval(() => {
      locHelp.style.display = myLat ? "none" : "block";
    }, 1500);"""

s = s.replace(old_timer, new_timer)

open(p, "w", encoding="utf-8").write(s)
print("GPS AUTO-HIDE FIXED OK!")