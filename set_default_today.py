p = "index.html"
s = open(p, encoding="utf-8").read()

# Auto-select "Today" filter on page load so Home shows only Today's fresh posts by default
default_today_js = """    // Auto-select Today filter on load
    setTimeout(() => {
      const btns = Array.from(document.querySelectorAll("button"));
      const todayBtn = btns.find(b => b.innerText.trim() === "Today");
      if (todayBtn) todayBtn.click();
    }, 300);

    // Initialize everything cleanly"""

if 'Auto-select Today filter on load' not in s:
    s = s.replace("    // Initialize everything cleanly", default_today_js, 1)

open(p, "w", encoding="utf-8").write(s)
print("DEFAULT TODAY FILTER SET OK!")