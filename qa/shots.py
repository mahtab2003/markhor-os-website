import subprocess,pathlib,sys
CH=str(pathlib.Path.home()/".cache/ms-playwright/chromium-1248/chrome-linux64/chrome")
R=pathlib.Path(__file__).parent.parent
jobs=[("index",1440,1100,""),("index",768,1000,""),("index",390,900,""),
 ("downloads",1440,1100,""),("downloads",390,900,""),("features",1440,1100,""),
 ("preview",768,1000,""),("faq",390,900,""),("guides",1440,900,""),
 ("blog-introducing-markhor-os",390,900,""),("donate",1440,900,""),("404",390,800,"")]
# variants via query-injected copies
def variant(src,name,js):
 s=(R/f"{src}.html").read_text().replace("</body>",f"<script>{js}</script></body>")
 (R/f"qa-{name}.html").write_text(s); return f"qa-{name}"
jobs.append((variant("index","dark","document.documentElement.classList.add('dark')"),1440,1100,"-dark"))
jobs.append((variant("index","drawer","setDrawer(true)"),390,850,"-drawer"))
jobs.append((variant("downloads","darkm","document.documentElement.classList.add('dark')"),390,900,"-dark"))
for name,w,h,suf in jobs:
 out=R/f"qa/{name.replace('qa-','')}-{w}{suf}.png"
 subprocess.run([CH,"--headless=new","--disable-gpu","--no-sandbox","--hide-scrollbars",
  f"--window-size={w},{h}","--virtual-time-budget=3000",f"--screenshot={out}",
  f"file://{R}/{name}.html"],capture_output=True)
 print(out.name, out.stat().st_size if out.exists() else "FAIL")
for f in R.glob("qa-*.html"): f.unlink()
