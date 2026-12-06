p = "index.html"
s = open(p, encoding="utf-8").read()

logo_svg = """<svg id="sBannerLogo" width="44" height="44" viewBox="0 0 100 100" style="border-radius:12px;box-shadow:0 2px 6px rgba(0,0,0,0.3);flex-shrink:0;">
  <defs>
    <linearGradient id="sBg" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#1d4ed8"/><stop offset="100%" stop-color="#1e3a8a"/></linearGradient>
    <linearGradient id="sGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#fde047"/><stop offset="50%" stop-color="#fb923c"/><stop offset="100%" stop-color="#ea580c"/></linearGradient>
  </defs>
  <rect width="100" height="100" rx="22" fill="url(#sBg)" stroke="#60a5fa" stroke-width="3"/>
  <text x="50" y="75" text-anchor="middle" font-family="Arial, sans-serif" font-weight="900" font-size="72" fill="url(#sGrad)" stroke="#fff" stroke-width="2">S</text>
</svg>"""

# Direct HTML replacement inside top blue banner
if 'id="sBannerLogo"' not in s:
    s = s.replace(
        '<h1>Local Chat Board</h1>',
        f'<div style="display:flex;align-items:center;justify-content:center;gap:10px;">{logo_svg}<h1 style="margin:0;">Local Chat Board</h1></div>',
        1
    )
    # Fallback if banner uses <h2> or <div> instead of <h1>
    if 'id="sBannerLogo"' not in s:
        s = s.replace(
            'Local Chat Board',
            f'<span style="display:inline-flex;align-items:center;gap:10px;vertical-align:middle;">{logo_svg}<span>Local Chat Board</span></span>',
            1
        )

open(p, "w", encoding="utf-8").write(s)
print("BANNER S-LOGO ADDED OK!")