#!/usr/bin/env python3
"""Markhor OS website generator. Plain HTML into repo root (GitHub Pages,
dev branch, relative links). ISO facts come ONLY from data/release.json."""
import json, pathlib, html, re, subprocess, datetime
ROOT = pathlib.Path(__file__).parent
# Canonical origin: GitHub Pages custom domain (see CNAME). The
# mahtab2003.github.io/markhor-os-website/ URL 301-redirects here, so
# canonicals, sitemap and robots must use this, not github.io.
SITE = "https://markhor-os.nxtsdev.com"
PAGES = []  # every page() call registers itself; sitemap is built from this

def page_url(fname):
    return SITE + "/" if fname == "index.html" else f"{SITE}/{fname}"
R = json.loads((ROOT / "data/release.json").read_text())
GH = R["links"]["desktop_github"]; ISSUES = R["links"]["desktop_issues"]

def icon(name, size=20, cls=""):
    s = (ROOT / f"assets/icons/{name}.svg").read_text()
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S).strip()
    s = s.replace('width="24"', f'width="{size}"').replace('height="24"', f'height="{size}"')
    return s.replace("<svg", f'<svg aria-hidden="true" class="{cls}"', 1)

NAV = [("Features","features.html","sparkles"),("Preview","preview.html","image"),
 ("Downloads","downloads.html","download"),("Releases","releases.html","package"),
 ("Guides","guides.html","book"),("Blog","blog.html","newspaper"),("FAQ","faq.html","help")]
DRAWER = [("Home","index.html","home")] + NAV + [
 ("Archives","archives.html","archive"),("Contributing","contributing.html","users"),
 ("Donate","donate.html","heart"),("Licence & credits","licence.html","scale")]

def logo(size=30):
    return (f'<img src="assets/logo/markhor-circle.svg" alt="" width="{size}" height="{size}" class="dark:hidden">'
            f'<img src="assets/logo/markhor-circle-white.svg" alt="" width="{size}" height="{size}" class="hidden dark:block">')

def page(fname, title, desc, body, current=None):
    PAGES.append(fname)
    # 404 gets no canonical and noindex; every real page canonicalises to
    # the custom domain and points crawlers at the sitemap.
    seo = ('<meta name="robots" content="noindex">\n' if fname == "404.html" else
           f'<link rel="canonical" href="{page_url(fname)}">\n'
           f'<link rel="sitemap" type="application/xml" href="{SITE}/sitemap.xml">\n')
    cur = current or fname
    nav = "".join(f'<a class="nav-link" href="{h}"{" aria-current=\"page\"" if h==cur else ""}>{t}</a>' for t,h,_ in NAV)
    # Plain text links only — owner 2026-12-18: off-canvas was too fancy.
    drawer = "".join(
      f'<a class="drawer-link" href="{h}"{" aria-current=\"page\"" if h==cur else ""}>{t}</a>'
      for t,h,_ in DRAWER)
    doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — Markhor OS</title>
<meta name="description" content="{desc}">
{seo}<link rel="icon" href="assets/logo/markhor-circle.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/site.css">
<script>try{{var t=localStorage.getItem("markhor-theme");if(t==="dark"||(!t&&matchMedia("(prefers-color-scheme: dark)").matches))document.documentElement.classList.add("dark")}}catch(e){{}}</script>
</head>
<body class="bg-mbg text-mtext dark:bg-dbg dark:text-dtext antialiased">
<a href="#main" class="sr-only focus:not-sr-only focus:absolute focus:z-[70] focus:m-3 focus:bg-msurface focus:px-4 focus:py-2 focus:rounded-lg dark:focus:bg-dsurface">Skip to content</a>
<header class="glass sticky top-0 z-40 border-b border-mborder dark:border-dborder">
 <div class="m-shell m-gutter flex items-center gap-3" style="min-height:60px">
  <a href="index.html" class="flex items-center gap-2.5 font-bold tracking-tight text-[1.05rem] mr-auto whitespace-nowrap" aria-label="Markhor OS home">{logo()}<span>Markhor <span class="text-maccent dark:text-daccent">OS</span></span></a>
  <nav class="hidden lg:flex items-center gap-0.5" aria-label="Main">{nav}</nav>
  <button id="theme-toggle" type="button" class="nav-link" aria-label="Toggle light and dark mode">
    <span class="dark:hidden">{icon("moon",19)}</span><span class="hidden dark:block">{icon("sun",19)}</span></button>
  <a href="downloads.html" class="btn btn-primary header-dl" style="padding:8px 16px">{icon("download",16)}Download</a>
  <button id="drawer-open" type="button" class="nav-link lg:hidden" aria-label="Open menu" aria-expanded="false" aria-controls="drawer">{icon("menu",22)}</button>
 </div>
</header>
<div id="drawer-backdrop" class="drawer-backdrop" aria-hidden="true"></div>
<aside id="drawer" class="drawer" role="dialog" aria-modal="true" aria-label="Menu" aria-hidden="true">
 <div class="drawer-head"><span>Menu</span>
  <button id="drawer-close" type="button" class="nav-link" aria-label="Close menu">{icon("x",20)}</button>
 </div>
 <nav class="flex flex-col" style="padding:8px 0" aria-label="Menu">{drawer}</nav>
 <div class="drawer-foot">
  <a class="drawer-link" href="{GH}">Markhor desktop on GitHub</a>
 </div>
</aside>
<main id="main">{body}</main>
<footer class="border-t border-mborder dark:border-dborder">
 <div class="m-shell m-gutter" style="padding-block:48px">
  <div class="grid gap-8 sm:grid-cols-2 lg:grid-cols-4">
   <div><div class="flex items-center gap-2.5 font-bold">{logo(32)}Markhor OS</div>
    <p class="text-sm text-msub dark:text-dsub" style="margin-top:12px;line-height:1.65">A lightweight Linux distribution based on Debian stable, with the Markhor desktop as its native desktop. Built by NXTSDEV as a hobby, with AI-assisted coding.</p></div>
   <nav aria-label="Project"><h2 class="font-semibold text-sm">Project</h2><ul class="text-sm text-msub dark:text-dsub" style="margin-top:12px;display:grid;gap:8px">
    <li><a class="hover:underline" href="features.html">Features</a></li><li><a class="hover:underline" href="preview.html">Preview</a></li>
    <li><a class="hover:underline" href="releases.html">Releases</a></li><li><a class="hover:underline" href="archives.html">Archives</a></li>
    <li><a class="hover:underline" href="blog.html">Blog</a></li></ul></nav>
   <nav aria-label="Help"><h2 class="font-semibold text-sm">Help</h2><ul class="text-sm text-msub dark:text-dsub" style="margin-top:12px;display:grid;gap:8px">
    <li><a class="hover:underline" href="guides.html">Guides</a></li><li><a class="hover:underline" href="guide-install.html">Install guide</a></li>
    <li><a class="hover:underline" href="guide-hardware-testing.html">Hardware testing</a></li>
    <li><a class="hover:underline" href="faq.html">FAQ</a></li><li><a class="hover:underline" href="contributing.html">Contributing</a></li>
    <li><a class="hover:underline" href="donate.html">Donate</a></li></ul></nav>
   <nav aria-label="Elsewhere"><h2 class="font-semibold text-sm">Elsewhere</h2><ul class="text-sm text-msub dark:text-dsub" style="margin-top:12px;display:grid;gap:8px">
    <li><a class="hover:underline" href="{GH}">Markhor desktop (GitHub)</a></li>
    <li><a class="hover:underline" href="{ISSUES}">Report a bug</a></li>
    <li><a class="hover:underline" href="licence.html">Licence &amp; credits</a></li>
    <li><a class="hover:underline" href="downloads.html">Downloads</a></li></ul></nav>
  </div>
  <div class="text-xs text-msub dark:text-dsub" style="margin-top:40px;padding-top:20px;border-top:1px solid rgb(127 127 127/.25);line-height:1.7">
   <p>Markhor OS and this website are free software under the GPL-3.0. Provided <strong>without any warranty</strong>; use at your own risk — no liability is accepted for data loss or damage. Back up before installing anything.</p>
   <p style="margin-top:8px">Based on Debian. Markhor OS is not Debian, and is not affiliated with or endorsed by the Debian Project. Not affiliated with Apple Inc.; macOS is a trademark of Apple Inc. Linux is a trademark of Linus Torvalds.</p>
  </div>
 </div>
</footer>
<script>
var d=document.documentElement;
document.getElementById("theme-toggle").addEventListener("click",function(){{
 d.classList.toggle("dark");try{{localStorage.setItem("markhor-theme",d.classList.contains("dark")?"dark":"light")}}catch(e){{}}}});
var dr=document.getElementById("drawer"),bd=document.getElementById("drawer-backdrop"),
    op=document.getElementById("drawer-open"),cl=document.getElementById("drawer-close"),last=null;
function setDrawer(open){{
 dr.classList.toggle("open",open);bd.classList.toggle("open",open);
 dr.setAttribute("aria-hidden",String(!open));op.setAttribute("aria-expanded",String(open));
 document.body.classList.toggle("drawer-locked",open);
 if(open){{last=document.activeElement;cl.focus()}}else if(last){{last.focus()}}}}
op.addEventListener("click",function(){{setDrawer(true)}});
cl.addEventListener("click",function(){{setDrawer(false)}});
bd.addEventListener("click",function(){{setDrawer(false)}});
document.addEventListener("keydown",function(e){{
 if(!dr.classList.contains("open"))return;
 if(e.key==="Escape")setDrawer(false);
 if(e.key==="Tab"){{var f=dr.querySelectorAll("a[href],button");if(!f.length)return;
  var first=f[0],lastEl=f[f.length-1];
  if(e.shiftKey&&document.activeElement===first){{e.preventDefault();lastEl.focus()}}
  else if(!e.shiftKey&&document.activeElement===lastEl){{e.preventDefault();first.focus()}}}}}});
dr.querySelectorAll("a").forEach(function(a){{a.addEventListener("click",function(){{setDrawer(false)}})}});
</script>
</body></html>'''
    (ROOT / fname).write_text(doc); return fname

def hero(pill, h1, lead):
    return (f'<p class="pill">{pill}</p>'
      f'<h1 class="font-bold tracking-tight" style="font-size:clamp(2rem,5vw,3.1rem);line-height:1.08;margin-top:16px">{h1}</h1>'
      f'<p class="text-msub dark:text-dsub" style="font-size:1.12rem;line-height:1.65;margin-top:16px;max-width:44rem">{lead}</p>')

def card(ic, t, text, href=None):
    inner = (f'<span class="icon-chip">{icon(ic,20)}</span><h3 class="card-heading" style="margin-top:14px">{t}</h3>'
             f'<p class="card-text text-sm text-msub dark:text-dsub">{text}</p>')
    if href: return f'<a class="card card-link" href="{href}">{inner}</a>'
    return f'<div class="card">{inner}</div>'

def shot(src, alt, caption):
    return (f'<figure class="shot"><img src="assets/screenshots/{src}" alt="{alt}" loading="lazy">'
            f'<figcaption class="shot-caption text-sm text-msub dark:text-dsub">{caption}</figcaption></figure>')

def honest():
    return f'''<div class="card card-flow">
 <span class="icon-chip">{icon("flask",20)}</span>
 <h3 style="font-size:1.15rem">Read this before you install anything</h3>
 <p class="text-msub dark:text-dsub">Markhor OS is a <strong>hobby project</strong> by NXTSDEV, written with
 <strong>AI-assisted coding</strong> and reviewed and tested by a human. Errors are expected — that is not
 modesty, it is a description of a young desktop (version {R["desktop_version"]}) in a young distribution. It comes with
 <strong>no warranty and no liability</strong> for data loss or damage. Try it in a virtual machine or from
 a spare USB stick first, keep backups, and please report what breaks.</p>
 <p><a class="btn btn-ghost" href="{ISSUES}">{icon("external",16)}Report a bug on GitHub</a></p></div>'''

def status_card():
    if R["download_url"]:
        rows = "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k,v in [
          ("Version",R["version"]),("Released",R["release_date"]),("File",R["iso_filename"]),
          ("Size",R["iso_size"]),("Architecture",R["architecture"]),
          ("SHA-256",f'<code>{R["iso_sha256"]}</code>' if R["iso_sha256"] else None)] if v)
        return (f'<div class="card card-flow"><p class="pill">{icon("check",14)} {R["status_label"]}</p>'
          f'<div class="prose-m"><table>{rows}</table></div>'
          f'<p><a class="btn btn-primary" href="{R["download_url"]}">{icon("download",16)}Download from GitHub Releases</a></p></div>')
    return (f'<div class="card card-flow"><p class="pill">{icon("flask",14)} {R["status_label"]}</p>'
      f'<h3 style="font-size:1.15rem">No public ISO yet</h3>'
      f'<p class="text-msub dark:text-dsub">{R["status_detail"]}</p>'
      f'<p class="text-msub dark:text-dsub">Planned host: {R["download_host"]}. Size, checksum and link will be '
      f'published together, from one data file, so they can never disagree between pages.</p></div>')

SHOTS = [
 ("desktop-light.png","Markhor desktop in light mode: menu bar, Dock, clock and calendar widgets on the Highlands wallpaper, a leaping markhor against the moon over mountains","The Markhor desktop, light. Menu bar, Dock, clock and calendar widgets. A real screenshot, not a mock-up. Highlands is the default wallpaper in the 0.1.1 ISO, live and installed alike."),
 ("desktop-dark-comp-off.png","Markhor desktop in dark mode on the Highlands wallpaper, dark Dock and widgets","The same desktop in dark mode, compositor off — the plain X11 path, with no black or white broken spaces. Highlands is the default wallpaper in the 0.1.1 ISO, live and installed alike."),
 ("start-menu.png","The Markhor menu open, showing About Markhor, System Settings, Toggle Dark Mode, Lock Screen and Log Out","The Markhor menu: About, System Settings, dark mode, lock and log out. Highlands is the default wallpaper in the 0.1.1 ISO, live and installed alike."),
 ("settings-moonlight.png","System Settings showing Moonlight search options with toggles for applications, files and notes, and calculator","System Settings. Moonlight is the desktop search; every toggle here controls a real setting. Highlands is the default wallpaper in the 0.1.1 ISO, live and installed alike."),
 ("lock-dark.png","Markhor lock screen in dark mode with a large clock and a password field for the demo user","The lock screen, dark, over the blurred Highlands wallpaper. Demo user shown. Highlands is the default wallpaper in the 0.1.1 ISO, live and installed alike."),
 ("os011-grub.png","Markhor OS 0.1.1 boot menu on the Highlands wallpaper in QEMU","The 0.1.1 ISO itself, booting in QEMU (UEFI): GRUB on Highlands, listing Markhor OS 0.1.1 with desktop 0.1.4.1."),
 ("os011-plymouth.png","Markhor OS boot splash with progress line","Plymouth splash with a real progress line, fed by the boot-progress callback."),
 ("os011-live-desktop.png","Markhor OS 0.1.1 live desktop in QEMU on Highlands","The live session of the tested 0.1.1 ISO in QEMU (UEFI), demo user."),
 ("os011-calamares-welcome.png","Calamares installer welcome screen for Markhor OS 0.1.1","The Calamares installer: light Markhor sidebar, readable contrast, real links."),
 ("os011-calamares-partitions.png","Calamares partitions page with current and after partition bars","Partitions, with Current and After bars: 300 MiB EFI, ext4 root, swap."),
 ("os011-calamares-installing.png","Calamares installing with screenshot slideshow and progress bar","Installing, with the screenshot slideshow and progress bar, in QEMU."),
 ("os011-greeter.png","Installed Markhor OS login screen on Highlands with demo user preselected","Installed system login: Highlands, the user preselected so only the password is typed, no raw locale code. Demo user Alex."),
 ("os011-installed-desktop.png","Installed Markhor OS 0.1.1 desktop after first login on Highlands","The installed system, ISO detached: first login to the Markhor desktop. 453 MB RAM used, 0 failed units."),
 ("os011-installed-settings.png","System Settings showing Highlands wallpaper on the installed system","System Settings on the installed system, showing Markhor Highlands as the wallpaper."),
 ("os011-bios-live.png","Markhor OS 0.1.1 BIOS live desktop in QEMU","BIOS live boot to the desktop. BIOS-mode installation is not proven."),
]

# ---------- home ----------
page("index.html","A lightweight Debian-based Linux with the Markhor desktop",
 "Markhor OS is a lightweight Linux distribution based on Debian stable, with the macOS-inspired Markhor desktop as its native desktop. GPL-3.0 hobby project by NXTSDEV.",
 f'''<div class="m-sections">
 <section style="text-align:center;padding-top:16px">
  <div class="flex justify-center">{logo(76)}</div>
  <p class="pill" style="margin-top:20px">{icon("flask",14)} {R["status_label"]} · Desktop {R["desktop_version"]}</p>
  <h1 class="font-bold tracking-tight" style="font-size:clamp(2.3rem,6vw,3.8rem);line-height:1.05;margin-top:18px">Debian underneath.<br>Markhor on top.</h1>
  <p class="text-msub dark:text-dsub" style="font-size:1.18rem;line-height:1.65;margin:18px auto 0;max-width:42rem">
   Markhor OS is a lightweight Linux distribution based on Debian stable, built from a minimal base with one
   desktop — Markhor, a macOS-inspired desktop written in Rust — set up properly from the first boot.
   No GNOME or KDE baggage, no second desktop hiding in the image.</p>
  <div class="flex flex-wrap justify-center" style="gap:12px;margin-top:28px">
   <a class="btn btn-primary" href="downloads.html">{icon("download",17)}Download status</a>
   <a class="btn btn-ghost" href="preview.html">{icon("image",17)}See it first</a>
   <a class="btn btn-ghost" href="{GH}">{icon("external",17)}Desktop on GitHub</a></div>
  <div class="block-top" style="max-width:62rem;margin-inline:auto">{shot(*SHOTS[0])}</div>
 </section>
 <section><h2 class="font-bold tracking-tight" style="font-size:1.8rem">What you actually get</h2>
  <p class="text-msub dark:text-dsub" style="margin-top:8px;max-width:44rem;line-height:1.65">Everything below is either true today or marked planned. No download counts, no testimonials, no invented numbers — this project is too young to have any, and would rather say so.</p>
  <div class="card-grid sm:grid-cols-2 lg:grid-cols-3">
   {card("package","Debian stable, Debian's repos","A minimal Debian stable base built from scratch, not a stripped or remastered Debian ISO. System and application updates come from Debian's own repositories, so security updates are Debian's, on Debian's schedule.")}
   {card("monitor","One native desktop","Markhor is the only desktop in the image: menu bar, Dock, Moonlight search, Control Hub, System Settings, widgets, lock screen. Bundled and configured during installation, not bolted on afterwards.")}
   {card("zap","Light, but complete","Measured in QEMU, stated plainly: 453 MB RAM at the installed desktop with a terminal open (up from 412 MB in 0.1 — newer desktop, firewall and update services), 3.4 GiB installed, 1.503 GiB ISO. Complete daily-driver set, no second desktop.")}
   {card("lock","LightDM, Markhor-styled","LightDM handles login, with Markhor login customisation, so the first screen you see belongs to the same design as the rest.")}
   {card("hard-drive","Calamares installer — proven in a VM","A full UEFI install to a virtual disk completed on 24 December 2026 and the installed system booted and logged in. BIOS install and real hardware are not proven yet, and the site keeps saying so.")}
   {card("shield","Sane security defaults","Firewall on with default-deny incoming, automatic security updates from Debian's security suite only, AppArmor enforcing in the installed system, no SSH server, no telemetry. Sensible defaults, not a hardened or audited system.")}
  </div></section>
 <section><div class="split-grid lg:grid-cols-2">
  <div><h2 class="font-bold tracking-tight" style="font-size:1.8rem;line-height:1.15">Familiar shape, honest limits</h2>
   <p class="text-msub dark:text-dsub" style="margin-top:14px;line-height:1.7">Markhor follows the macOS shape people already know — a menu bar that belongs to the focused app, a Dock that overlays windows, traffic-light window controls, a Settings app where multi-value fields open a preview with Apply and Cancel instead of changing things behind your back. It is an original implementation for Linux, not macOS, and not affiliated with Apple.</p>
   <p class="text-msub dark:text-dsub" style="margin-top:12px;line-height:1.7">The rules the desktop is built under carry into the distribution: no dead toggles, no black or white broken spaces, human-readable names, and permission asked only when it is genuinely required.</p>
   <p style="margin-top:20px"><a class="btn btn-ghost" href="features.html">All features {icon("chevron-right",16)}</a></p></div>
  {shot(*SHOTS[3])}
 </div></section>
 <section>{honest()}</section>
 <section><h2 class="font-bold tracking-tight" style="font-size:1.8rem">Start here</h2>
  <div class="card-grid sm:grid-cols-2 lg:grid-cols-4">
   {card("download","Downloads","The 0.1.1 ISO, its exact size and SHA-256, and the honest per-platform table.","downloads.html")}
   {card("book","Install guide","Write a USB stick, boot live, install, and verify what you downloaded.","guide-install.html")}
   {card("palette","Customisation","Themes, wallpaper, Dock, icons and the Theme Editor.","guide-customisation.html")}
   {card("terminal","Development","How the ISO is built, and how to build it yourself.","guide-development.html")}
  </div></section>
</div>''')

# ---------- features ----------
feats = [
 ("package","Debian stable base","Built from a minimal Debian stable base from scratch. Not a remaster: nothing is stripped out of someone else's ISO, so what is in the image is there because it was put there."),
 ("refresh","Debian repositories by default","Applications and security updates come from Debian. That means Debian's catalogue, Debian's signing, and no home-made package archive pretending to be a distribution."),
 ("monitor","Markhor desktop, native","Menu bar, Dock, Moonlight search, Control Hub, notifications, widgets, screen saver, lock screen and System Settings — written in Rust for X11, version "+R["desktop_version"]+"."),
 ("settings","Settings that do things","Appearance, wallpaper placement modes with real previews, displays, keyboard, network, Bluetooth, sound, users, disks, default apps. A toggle that controls nothing is treated as a release blocker."),
 ("palette","Theme Editor","Colours, radii and spacing are tokens, not hard-coded values, and the Theme Editor edits them. This website uses the desktop's own tokens, which is why it looks like the desktop."),
 ("search","Moonlight search","Applications, files and notes, and calculator conversions, with each result kind switchable in Settings."),
 ("lock","Login and lock","LightDM with Markhor login customisation, and a Markhor lock screen. Login presets and spacing are configurable in Settings."),
 ("layout-grid","No second desktop","No GNOME, no KDE, no fallback session taking space in the image. One desktop, set up during installation."),
 ("shield","Plain about security","nftables firewall default-deny incoming, security-suite-only automatic updates, AppArmor enforcing once installed, no SSH server, no telemetry — verified in the installed VM, and not claimed as hardening. Non-free firmware is an explicit, reversible decision, documented in the release notes."),
 ("hard-drive","Calamares installer","Branded, offline, with partition bars and a screenshot slideshow. Proven end to end in a UEFI virtual machine for 0.1 and 0.1.1; BIOS install and real hardware unproven."),
 ("cpu","Platforms, honestly","The ISO is amd64. arm64 and Raspberry Pi images are planned next and will only be published after real testing; i386 and armhf get the desktop .deb only, for reasons stated on the downloads page."),
 ("scale","GPL-3.0","Our code and this site are GPL-3.0. Debian packages keep their own licences. See Licence & credits."),
]
page("features.html","Features","What Markhor OS includes: Debian stable base, Markhor desktop, LightDM, Calamares installer — with planned things marked planned.",
 f'''<div class="m-sections"><section>{hero("Features","Lightweight, complete, and specific about which is which.",
  "A distribution page usually lists adjectives. This one lists components, and marks anything not yet proven as planned. If a claim here ever stops being true, that is a bug — please report it.")}
 <div class="card-grid sm:grid-cols-2 lg:grid-cols-3">{''.join(card(*f) for f in feats)}</div></section>
 <section><h2 class="font-bold tracking-tight" style="font-size:1.8rem">What is deliberately not here</h2>
 <div class="prose-m"><ul>
  <li><strong>No own full package repository.</strong> Debian already does this well. Our own signed repository, when it exists, will carry the Markhor desktop only.</li>
  <li><strong>No telemetry, no accounts, no store.</strong> Nothing in Markhor OS phones home to us. Debian's normal package downloads are between you and your Debian mirror.</li>
  <li><strong>No AI features in the desktop.</strong> The code is AI-assisted; the running system is a desktop, not an assistant.</li>
  <li><strong>No invented performance numbers.</strong> Memory figures are QEMU measurements in stated conditions (453 MB installed desktop, terminal open); boot times under emulation are meaningless, so none are claimed.</li>
  <li><strong>No support contract.</strong> It is a hobby project. Bug reports are welcome; response times are not promised.</li>
 </ul></div></section>
 <section>{shot(*SHOTS[1])}</section><section>{honest()}</section></div>''')

# ---------- preview ----------
page("preview.html","Preview","Real screenshots of the Markhor desktop — light and dark, Settings, menu and lock screen — plus the 0.1.1 ISO itself in QEMU.",
 f'''<div class="m-sections"><section>{hero("Preview","Real screenshots. Demo user, no mock-ups.",
  "The desktop screenshots are scripted proof screenshots of the actual Markhor desktop (version "+R["desktop_version"]+") with its default, the Highlands wallpaper, taken on a test display. They are not renders and not retouched. The rest are the finished 0.1.1 ISO itself in QEMU — boot menu, splash, live session, installer, the login screen, the installed system after first login, and BIOS live boot. Demo user Alex only.")}
 </section>
 {''.join(f"<section>{shot(*s)}</section>" for s in SHOTS)}
 <section>{honest()}</section></div>''')

# ---------- downloads ----------
page("downloads.html","Downloads","Download Markhor OS: honest ISO status, size, SHA-256 checksum and verification instructions.",
 f'''<div class="m-sections"><section>{hero("Downloads","One ISO, one checksum, no theatre.",
  "Markhor OS 0.1.1, released 24 December 2026: Debian 13.8 with Markhor desktop 0.1.4.1. The file, its exact size and its SHA-256 are read from a single data file, so the home page, releases and archives can never quote different numbers.")}
 <div class="block-top">{status_card()}</div></section>
 <section><h2 class="font-bold tracking-tight" style="font-size:1.8rem">The details, as they stand</h2>
 <div class="prose-m"><table>
  <tr><th>Base</th><td>{R["base"]}</td></tr>
  <tr><th>Desktop</th><td>{R["desktop"]}</td></tr>
  <tr><th>Architecture</th><td>{R["architecture"]}</td></tr>
  <tr><th>Installer</th><td>{R["installer"]}</td></tr>
  <tr><th>ISO size</th><td>{R["iso_size"] or "Not known yet — the ISO is still being built and tested."}</td></tr>
  <tr><th>SHA-256</th><td>{f"<code>{R['iso_sha256']}</code>" if R["iso_sha256"] else "Published with the ISO, never before it."}</td></tr>
  <tr><th>Host</th><td>{R["download_host"]}</td></tr>
 </table></div></section>
 <section><h2 class="font-bold tracking-tight" style="font-size:1.8rem">Platforms, honestly</h2>
 <div class="prose-m"><table><tr><th>Platform</th><th>Status</th><th>What it means</th></tr>
 {''.join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a,b,c in R["platforms"])}
 </table>
 <p>Desktop packages (.deb, version {R["desktop_version"]}, all four architectures) are in the <a href="{R['links']['desktop_releases']}">Markhor desktop releases</a>. Markhor OS is a hobby project based on Debian 13. Images are tested in virtual machines as stated per platform; real-hardware testing is limited. Back up your data before installing. Secure Boot must be turned off to boot the ISO.</p></div></section>
 <section><h2 class="font-bold tracking-tight" style="font-size:1.8rem">Lightweight and security, measured</h2>
 <div class="prose-m"><ul>
 <li><strong>Size:</strong> ISO 1.503 GiB, smaller than 0.1 (1.52 GiB) after dropping duplicate applications; 1,289 live packages, 1,201 installed, 3.4 GiB used on the installed root.</li>
 <li><strong>Memory:</strong> 453 MB RAM at the installed desktop with a terminal open in QEMU, up from 412 MB in 0.1 — the newer desktop plus the services below. Stated plainly rather than hidden; zram is enabled.</li>
 <li><strong>Firewall:</strong> nftables on, default-deny incoming; exceptions are loopback, established replies, ICMP and mDNS (UDP 5353, for driverless printers). No TCP port listens on an external interface; CUPS is localhost-only.</li>
 <li><strong>Automatic updates:</strong> Debian security suite only, daily package lists, never reboots on its own.</li>
 <li><strong>AppArmor</strong> enforcing in the installed system (111 profiles, 12 in enforce mode); <strong>no SSH server</strong>; <strong>no telemetry</strong>.</li>
 <li><strong>Live session:</strong> user <code>markhor</code>, password <code>markhor</code>, autologin with passwordless sudo in the live session only. An installed system has only the user you create. <strong>Secure Boot must be off</strong> to boot the ISO.</li>
 </ul><p>These are sane desktop defaults, verified in the installed virtual machine — not a hardened or audited system, and not claimed as one.</p></div></section>
 <section><h2 class="font-bold tracking-tight" style="font-size:1.8rem">Verify what you downloaded</h2>
 <div class="prose-m"><p>An ISO is a whole operating system. Check it before you boot it — a truncated download and a tampered file look identical until you do.</p>
 <pre><code>sha256sum markhor-os-*.iso
# compare the output, character for character, with the SHA-256 above</code></pre>
 <p>On Windows, <code>certutil -hashfile markhor-os.iso SHA256</code> does the same job. If the checksum differs, delete the file and download it again; do not install from it.</p>
 <p>Then follow the <a href="guide-install.html">install guide</a>. Prefer to look around first? The live session runs without touching your disk, and a virtual machine is the safest first test of a young distribution.</p></div></section>
 <section><h2 class="font-bold tracking-tight" style="font-size:1.8rem">Test it on real hardware</h2>
 <div class="prose-m"><p><strong>No Markhor OS ISO has been tested on real hardware by us yet</strong> — everything above is virtual-machine testing, and a virtual machine cannot prove Wi-Fi, graphics, sound or suspend on your computer. If you boot the live session on a real machine, the <a href="guide-hardware-testing.html">hardware testing guide</a> is the kit: USB writing for Linux, Windows and macOS, checksum checks, a pass/fail checklist, an anonymised log collector, and where to send the report. Live session first, spare disk only for installing, backups before anything.</p></div></section>
 <section><h2 class="font-bold tracking-tight" style="font-size:1.8rem">Known issues</h2>
 <div class="prose-m"><ul>{''.join(f"<li>{k}</li>" for k in R["known_issues"])}</ul></div></section>
 <section>{honest()}</section></div>''')

# ---------- releases / archives ----------
page("releases.html","Releases","Markhor OS releases and release notes, with testing stated honestly.",
 f'''<div class="m-sections"><section>{hero("Releases","Releases, and what was actually tested.",
  "Each release here states what was proven, where, and what was not. A virtual-machine boot is not real hardware, and this page will keep saying so.")}
 <div class="block-top">{status_card()}</div></section>
 <section><h2 class="font-bold tracking-tight" style="font-size:1.8rem">How a release earns its place here</h2>
 <div class="prose-m"><ol>
  <li>The ISO is built from the distribution repository, from a clean checkout.</li>
  <li>It is boot-tested in QEMU: live session, desktop, network and package tools.</li>
  <li>The installer is run to a virtual disk, and the installed system is rebooted and logged into.</li>
  <li>Screenshots and checksums are taken from that exact image.</li>
  <li>Known issues are written down before the link is published, not after someone finds them.</li></ol>
 <p>{'Proven so far for the current image: ' + '; '.join(R["tested"]) + '.' if R["tested"] else "No image has completed that list yet, which is exactly why there is no download link."}</p>
 <p>The desktop has its own releases, separately, at <a href="{GH}">github.com/mahtab2003/Markhor</a> — currently v{R["desktop_version"]}. Markhor OS versions will not pretend to be desktop versions.</p></div></section>
 <section><h2 class="font-bold tracking-tight" style="font-size:1.8rem">0.1.1 — 24 December 2026</h2>
 <div class="prose-m"><ul>
 <li>Markhor desktop 0.1.4.1 on Debian 13.8; Highlands default wallpaper everywhere: boot menu, splash, login, live and installed desktop.</li>
 <li>Login screen fixed: your user is preselected, no raw locale code in the top bar. Plymouth splash gained a real progress line. Installer restyled with readable contrast, partition bars and a screenshot slideshow.</li>
 <li>Duplicate applications dropped (Evince, mpv, Ristretto, KDE System Settings); ISO 1.503 GiB vs 1.52 GiB, packages 1,289 vs 1,342. RAM 453 MB vs 412 MB in QEMU — up, stated plainly.</li>
 <li>Security defaults added and verified installed: nftables default-deny incoming, security-only automatic updates, AppArmor, no SSH server, no telemetry.</li>
 <li>Full UEFI install proven in QEMU again on the final image; BIOS live boot proven. BIOS install, real hardware and apt over the internet remain unproven. Secure Boot must be off for the ISO.</li>
 </ul><p>Full notes and the ISO: <a href="{R['links']['os_release']}">GitHub Release v0.1.1</a>. Test record and screenshots are in the <a href="{R['links']['os_github']}">MarkhorOS repository</a>.</p></div></section>
 <section><h2 class="font-bold tracking-tight" style="font-size:1.8rem">Earlier releases</h2>
 <div class="prose-m"><ul>{''.join(f"<li><strong>{x['version']}</strong> ({x['date']}): {x['note']} SHA-256 <code>{x['iso_sha256']}</code></li>" for x in R["previous_releases"])}</ul></div></section>
 <section>{honest()}</section></div>''')

prev = R["previous_releases"]
page("archives.html","Archives","Older Markhor OS images and checksums.",
 f'''<div class="m-sections"><section>{hero("Archives","Old images, kept honestly.",
  "Superseded ISOs will stay listed here with their checksums and the reason they were superseded. Unpublished and untested builds are never linked.")}
 <div class="block-top">{''.join(f'<div class="card card-flow"><h3>Markhor OS {p["version"]} — {p["date"]}</h3><p class="text-msub dark:text-dsub">{p.get("note","")}</p><div class="prose-m"><table><tr><th>File</th><td>{p["iso_filename"]}</td></tr><tr><th>Size</th><td>{p["iso_size"]}</td></tr><tr><th>SHA-256</th><td><code>{p["iso_sha256"]}</code></td></tr></table></div></div>' for p in prev) if prev else
  f'<div class="card card-flow"><span class="icon-chip">{icon("archive",20)}</span><h3 style="font-size:1.15rem">Nothing archived yet</h3><p class="text-msub dark:text-dsub">There has been no public Markhor OS release, so there is nothing to archive. This page exists so that the first release has somewhere honest to retire to, with its checksum intact.</p></div>'}
 </div></section></div>''')

def guide(fname, title, desc, lead, body_html):
    page(fname, title, desc,
      f'<div class="m-sections"><section>{hero("Guides", title, lead)}'
      f'<div class="prose-m block-top">{body_html}</div></section>'
      f'<section>{honest()}</section></div>', current="guides.html")

page("guides.html","Guides","Install, getting started, customisation and development guides for Markhor OS.",
 f'''<div class="m-sections"><section>{hero("Guides","Guides that say what happens, including the risky parts.",
  "Written for someone who has installed Linux before, or is willing to read carefully once. Destructive steps are labelled destructive.")}
 <div class="card-grid sm:grid-cols-2">
  {card("hard-drive","Install Markhor OS","Verify the ISO, write a USB stick, boot live, install, first reboot. Includes the backup warning in the place where it matters.","guide-install.html")}
  {card("cpu","Hardware testing","Real hardware is untested by us. Boot the live ISO, work the pass/fail checklist, collect anonymised logs, report what happened.","guide-hardware-testing.html")}
  {card("monitor","Getting started","The menu bar, Dock, Moonlight, Control Hub, Settings, updates and installing software with Debian's tools.","guide-getting-started.html")}
  {card("palette","Customisation","Light and dark, wallpaper placement, themes and the Theme Editor, icon packs, Dock behaviour, login screen.","guide-customisation.html")}
  {card("terminal","Development: build the ISO","What the distribution is made of, how the image is built and tested, and how to reproduce it.","guide-development.html")}
 </div></section></div>''')

guide("guide-install.html","Install Markhor OS","Verify, write a USB stick, boot the live session and install Markhor OS safely.",
 "About twenty minutes of attention, most of it before you press Install. Check the downloads page for the real file, checksum and current status.",
 f'''<h2>0. Back up first</h2>
 <p>Installing an operating system repartitions disks. Markhor OS is young, AI-assisted, and comes with no warranty and no liability. If a disk holds the only copy of something, that disk is not a test disk. A virtual machine or a spare computer is the right first install.</p>
 <h2>1. Download and verify</h2>
 <p>Get the ISO and its SHA-256 from the <a href="downloads.html">downloads page</a>, then:</p>
 <pre><code>sha256sum markhor-os-*.iso</code></pre>
 <p>Compare the whole string. A mismatch means stop.</p>
 <h2>2. Write a USB stick</h2>
 <p><strong>This erases the stick.</strong> Use a stick you can lose, 8 GB or larger is comfortable. On Linux, identify the device first and check it twice — writing to the wrong device destroys that device's data:</p>
 <pre><code>lsblk                      # find the USB stick, e.g. /dev/sdX
sudo dd if=markhor-os.iso of=/dev/sdX bs=4M status=progress oflag=sync</code></pre>
 <p>If <code>dd</code> makes you nervous, it should: a graphical writer such as GNOME Disks, KDE ISO Image Writer or balenaEtcher does the same job with a device picker. On Windows, Rufus in DD image mode is the usual route.</p>
 <h2>3. Boot the live session</h2>
 <p>Restart, open your firmware boot menu (often F12, F8, Esc or Del — your machine's manual knows), and choose the USB stick. <strong>Secure Boot must be off to boot the ISO</strong> — the live GRUB is unsigned. The installed system gets Debian signed shim and GRUB.</p>
 <p>The live session runs entirely from the stick and memory. Check the things a virtual machine cannot prove for us: display resolution, Wi-Fi, sound, suspend, trackpad. If something is broken live, it will be broken installed. Real hardware is untested by us, so please work through the <a href="guide-hardware-testing.html">hardware testing checklist</a> and report pass or fail with your hardware model — that report is the gate this project has not passed yet.</p>
 <h2>4. Install</h2>
 <p>The installer is Calamares (Install Markhor OS in the live session; live user markhor, password markhor). It asks for language, location, keyboard, disk, and your user. Two decisions deserve real attention:</p>
 <ul><li><strong>Disk and partitioning.</strong> Erase-disk is exactly what it says — back up first. For dual boot, shrink the existing system from inside that system first, and keep its recovery media. Encrypted (LUKS) and manual dual-boot installs are <strong>not proven in 0.1.1</strong>; they are QEMU-proven on amd64 only in the unreleased dev builders (LUKS2 with unencrypted ESP + /boot, manual install into free space reusing an existing ESP, against a marker fixture). <strong>Windows dual-boot is not proven</strong> — no NTFS, BitLocker or Windows Boot Manager test. If you test dual-boot with Windows on a spare disk, shrink from inside Windows, save the BitLocker recovery key off the machine, and turn off Fast Startup.</li>
 <li><strong>Encryption passphrase.</strong> If you encrypt, losing the passphrase means losing the data. There is no reset and no recovery service.</li>
 <li><strong>Your password.</strong> It is also your administrator password via sudo. There is no account with us and no recovery service; if you lose it, you recover it locally or reinstall.</li></ul>
 <h2>5. First boot</h2>
 <pre><code>sudo apt update &amp;&amp; sudo apt full-upgrade</code></pre>
 <p>Then read <a href="guide-getting-started.html">Getting started</a>. If the installed system does not boot, the live stick still does — your data is reachable from there, which is another reason to keep it.</p>''')


guide("guide-hardware-testing.html","Hardware testing","Markhor OS is untested on real hardware: USB writing, Secure Boot, the pass/fail checklist, anonymised logs and how to report.",
 "Everything we have proven is in virtual machines. This is how you prove — or break — it on a real computer, and tell us exactly what happened.",
 f'''<h2>The honest starting point</h2>
 <p><strong>Markhor OS has not been tested on real hardware by its developers.</strong> Live boot, installation and first login are proven in QEMU for amd64 and arm64 (see <a href="releases.html">Releases</a>), but firmware, Wi-Fi, GPU, sound, suspend, touchpads and battery behaviour on real machines are unproven. This page is the test kit. A careful failure report is worth as much as a pass.</p>
 <p>Markhor OS is a hobby project with AI-assisted coding, GPL-3.0, <strong>no warranty and no liability</strong> for data loss. Live session first. <strong>Do not install on your main disk first</strong> — spare disk, spare computer or virtual machine, with backups on separate media. Dual-boot and encrypted installs are not proven in 0.1.1; do not test them on a disk you need. (Since 0.1.1 they are QEMU-proven on amd64 in unreleased dev builds only — LUKS2 erase-disk and manual dual-boot against a marker fixture; Windows dual-boot and real hardware remain unproven.)</p>
 <h2>1. Download and verify</h2>
 <p>Get the ISO and SHA-256 from <a href="downloads.html">Downloads</a>, then verify before writing anything. A mismatch means delete and re-download.</p>
 <pre><code>sha256sum markhor-os-0.1.1-amd64.iso        # Linux
shasum -a 256 markhor-os-0.1.1-amd64.iso    # macOS
Get-FileHash .\\markhor-os-0.1.1-amd64.iso -Algorithm SHA256   # Windows PowerShell
certutil -hashfile markhor-os-0.1.1-amd64.iso SHA256           # Windows cmd</code></pre>
 <h2>2. Write a USB stick (4 GB or more; writing erases it)</h2>
 <ul><li><strong>Linux:</strong> GNOME Disks (Restore Disk Image), KDE ISO Image Writer or balenaEtcher; or <code>lsblk</code> to identify the stick, then <code>sudo dd if=markhor-os-0.1.1-amd64.iso of=/dev/sdX bs=4M status=progress oflag=sync</code> — whole device, not a partition, and check the device twice.</li>
 <li><strong>Windows:</strong> Rufus (choose <strong>DD mode</strong> if asked) or balenaEtcher.</li>
 <li><strong>macOS:</strong> balenaEtcher; or <code>diskutil list</code>, <code>diskutil unmountDisk /dev/diskN</code>, then <code>sudo dd if=markhor-os-0.1.1-amd64.iso of=/dev/rdiskN bs=4m</code>.</li></ul>
 <h2>3. Boot — Secure Boot must be off</h2>
 <p><strong>Secure Boot must be turned off to boot the ISO</strong> — the live boot loader is unsigned, a stated limitation of the current image. Restart, open the firmware boot menu (commonly F12, F8, Esc or Del; Dell F12, HP Esc then F9, Lenovo F12, ASUS Esc/F8, MSI F11 — your manual knows), choose the USB stick, UEFI entry preferred. The arm64 image is UEFI-only and is not a Raspberry Pi image. Note anything you had to change in firmware; that is report material.</p>
 <p>The live session logs in automatically as user <code>markhor</code>, password <code>markhor</code>, passwordless sudo in the live session only, and does not touch your disk.</p>
 <h2>4. The checklist</h2>
 <p>Copy this into your report. Machine first — make/model, CPU, RAM, GPU, Wi-Fi chip if known, UEFI or BIOS, image and checksum verified. <strong>No serial numbers.</strong> Then mark each row Pass, Fail or N/A with notes: exact error text beats adjectives.</p>
 <table><tr><th>Test</th><th>What to check</th><th>Pass / Fail / N/A</th><th>Notes</th></tr>
 <tr><td>Boot</td><td>Reaches the desktop; firmware fiddling needed</td><td></td><td></td></tr>
 <tr><td>Wi-Fi</td><td>Networks listed, connect, browse</td><td></td><td></td></tr>
 <tr><td>Ethernet</td><td>Cable in, address obtained, browse</td><td></td><td></td></tr>
 <tr><td>GPU / resolution / HiDPI</td><td>Native resolution, scaling, external monitor</td><td></td><td></td></tr>
 <tr><td>Sound out</td><td>Speakers, headphones, volume keys</td><td></td><td></td></tr>
 <tr><td>Microphone</td><td>Level meter or recording works</td><td></td><td></td></tr>
 <tr><td>Suspend / resume</td><td>Lid close or suspend, wake, Wi-Fi and sound back</td><td></td><td></td></tr>
 <tr><td>Battery</td><td>Percentage plausible, charging state shown</td><td></td><td></td></tr>
 <tr><td>Touchpad</td><td>Move, click, two-finger scroll</td><td></td><td></td></tr>
 <tr><td>Touchscreen</td><td>Tap and scroll (N/A if none)</td><td></td><td></td></tr>
 <tr><td>Keyboard layout</td><td>Layout correct, brightness/volume/Fn keys</td><td></td><td></td></tr>
 <tr><td>Bluetooth</td><td>Pair a device, works after reconnect</td><td></td><td></td></tr>
 <tr><td>Webcam</td><td>Camera shows a picture</td><td></td><td></td></tr>
 <tr><td>USB</td><td>Another drive mounts, files readable, eject clean</td><td></td><td></td></tr>
 <tr><td>Printing</td><td>Printer discovered, test page prints</td><td></td><td></td></tr>
 <tr><td>Install (spare disk only)</td><td>Installer completes; partitioning choice</td><td></td><td></td></tr>
 <tr><td>Installed boot</td><td>Stick removed, boots to login, your user logs in</td><td></td><td></td></tr></table>
 <h2>5. Collect anonymised logs</h2>
 <p><a href="{R["links"]["os_github"]}/blob/dev/tools/collect-hw-logs.sh">collect-hw-logs.sh</a> in the distribution repository gathers hardware lists, network/display/audio/battery state, failed units and kernel/journal errors into a text report in your home directory, redacting hostname, username, MAC/IP addresses, UUIDs and serials. It asks for no sudo and sends nothing over the network. It is not inside the 0.1.1 ISO, so copy it to a second stick or download it in the live session, then run <code>bash collect-hw-logs.sh</code>. <strong>Read the report before attaching it</strong> — redaction is best-effort and you are the final check.</p>
 <h2>6. Send the report</h2>
 <p>Open a <a href="{R["links"]["os_issues"]}/new?template=hardware-report.yml">hardware report issue</a> with the machine details, the checklist, firmware changes and the log report if you collected one. A photo of a failed boot screen helps — check it shows no serial stickers or anything personal. The full kit, including per-make boot keys, is <a href="{R["links"]["os_github"]}/blob/dev/docs/HARDWARE-TESTING.md">docs/HARDWARE-TESTING.md</a> in the repository. Thank you: real hardware is the gate, and reports are how it gets passed honestly.</p>''')

guide("guide-getting-started.html","Getting started","The Markhor desktop in Markhor OS: menu bar, Dock, Moonlight, Settings, updates and software.",
 "If you have used macOS, the shape will be familiar. Underneath it is Debian, and nothing hides that from you when you want it.",
 f'''<h2>The desktop, briefly</h2>
 <ul><li><strong>Menu bar</strong> — the top bar belongs to the focused application, with the Markhor menu at the left: About, System Settings, dark mode, lock, log out.</li>
 <li><strong>Dock</strong> — overlays windows rather than reserving a band, so a maximised app uses the whole screen. Size, position, magnification and auto-hide live in Settings, Desktop &amp; Dock.</li>
 <li><strong>Moonlight</strong> — desktop search for applications, files and notes, plus calculator conversions. Each result kind can be switched off in Settings.</li>
 <li><strong>Control Hub</strong> — Wi-Fi, Bluetooth, sound and brightness in one place.</li>
 <li><strong>System Settings</strong> — every control is wired to a real setting. Multi-value fields open a preview with Apply and Cancel.</li>
 <li><strong>Widgets</strong> — clock and calendar on the desktop, in the same tokens as everything else.</li></ul>
 <h2>Software and updates</h2>
 <p>Markhor OS uses Debian's repositories, so Debian's tools are the tools:</p>
 <pre><code>sudo apt update
sudo apt full-upgrade
apt search &lt;name&gt;
sudo apt install &lt;package&gt;</code></pre>
 <p>Anything in Debian stable is available. Installing another whole desktop environment is possible — it is your computer — but it is not what this distribution tests, and login and theming may stop agreeing with each other.</p>
 <h2>Files, terminal, and the honest edges</h2>
 <p>Markhor ships its own applications where they exist and sensible Debian ones where they do not yet. Young software has edges: some Settings panes are deeper than others, hardware paths that were only ever tested in a virtual machine may surprise you, and GTK and Qt applications are themed rather than rewritten. The <a href="faq.html">FAQ</a> and the known issues on the <a href="downloads.html">downloads page</a> keep the current list.</p>
 <h2>When something breaks</h2>
 <p>Note what you did, what you expected, and what happened; a screenshot helps more than an adjective. Then <a href="{ISSUES}">open an issue</a>. That loop — a real person, on real hardware, saying exactly what is wrong — is how this desktop got this far.</p>''')

guide("guide-customisation.html","Customisation","Themes, wallpaper, Dock, icons and the Theme Editor in Markhor OS.",
 "Nothing visual is hard-coded on purpose. Colours, radii and spacing are tokens, and the desktop gives you the editor for them.",
 '''<h2>Light and dark</h2>
 <p>Toggle Dark Mode in the Markhor menu, or set appearance properly in Settings. The desktop, widgets, lock screen and themed applications follow together; a surface left white in dark mode is a bug, not a style.</p>
 <h2>Wallpaper</h2>
 <p>Settings, Wallpaper: pick from the bundled wallpapers or your own files through the file-selection panel, with placement modes — fill, fit, stretch, centre, tile — previewed before you apply. Apply and Cancel mean what they say.</p>
 <h2>Themes and the Theme Editor</h2>
 <p>Themes are token files: background, surface, text, secondary text, accent, border, card and window radii, Dock and widget radii, the spacing scale, surface alpha for frosted glass, traffic-light colours. The Theme Editor edits those tokens with a preview, so a theme is a file you can keep, share and version — not a pile of clicks you cannot reproduce.</p>
 <p>This website is built from the desktop's own light and dark tokens, with one documented deviation: light secondary text is darkened slightly for web contrast. That is the level of sameness the tokens are for.</p>
 <h2>Icons, cursor, Dock, login</h2>
 <ul><li><strong>Icon packs</strong> — the pack's icons win over custom renders, mapped per pack, with no letter-only placeholders.</li>
 <li><strong>Dock</strong> — icon size, magnification, position, auto-hide and its delay, running and recent apps, hot corners.</li>
 <li><strong>Menu bar and Control Hub</strong> — what shows, and where.</li>
 <li><strong>Login screen</strong> — presets, spacing and box position, previewed in Settings.</li>
 <li><strong>Motion</strong> — animation settings, including turning it down. Reduced motion is a real setting, not a suggestion.</li></ul>
 <h2>Keep your changes</h2>
 <p>Configuration lives in your home directory in readable files. Back that directory up and your desktop is reproducible on the next install — which, with a young distribution, is a genuinely useful property.</p>''')

guide("guide-development.html","Development: build the ISO","How Markhor OS is built from a minimal Debian stable base, tested in QEMU, and reproduced.",
 "A distribution you cannot rebuild is a download, not free software in any useful sense. This is what the image is made of and how it is proven.",
 f'''<h2>What it is made of</h2>
 <ul><li><strong>Base:</strong> {R["base"]}.</li>
 <li><strong>Desktop:</strong> {R["desktop"]}, Rust, X11, from <a href="{GH}">github.com/mahtab2003/Markhor</a>.</li>
 <li><strong>Login:</strong> LightDM with Markhor login customisation.</li>
 <li><strong>Installer:</strong> {R["installer"]}.</li>
 <li><strong>Repositories:</strong> Debian's, by default. A signed repository carrying only the Markhor desktop is planned.</li>
 <li><strong>Architecture:</strong> {R["architecture"]}.</li></ul>
 <h2>Principles the build follows</h2>
 <ul><li>Build minimal from scratch; never strip or remaster a Debian ISO.</li>
 <li>One desktop. If a package drags in a second desktop stack, that is a decision to argue about, not an accident to ship.</li>
 <li>No dead toggles and no broken spaces — the desktop's rules apply to the image.</li>
 <li>Demo users in screenshots and test images, never a real person's account.</li>
 <li>Non-free firmware is an explicit, documented, reversible decision, because Wi-Fi that works and a purely free image are both real values.</li></ul>
 <h2>Building it</h2>
 <p>The distribution repository is public: <a href="{R['links']['os_github']}">github.com/mahtab2003/MarkhorOS</a>, dev branch.</p>
 <pre><code># on a Debian or Ubuntu host, as root, with the tooling in README.md
git clone https://github.com/mahtab2003/MarkhorOS.git
cd MarkhorOS &amp;&amp; git checkout dev
mkdir -p input &amp;&amp; cp /path/to/markhor_X.Y.Z_amd64.deb input/
sudo ./build.sh</code></pre>
 <p>Expect to need several gigabytes of free disk and patience: a from-scratch base downloads a lot of Debian. The 0.1.1 image measured 1.503 GiB; build times depend on your machine and mirror, so none are claimed.</p>
 <h2>Testing it</h2>
 <pre><code>qemu-system-x86_64 -m 4096 -smp 4 -cdrom markhor-os.iso \\
  -drive file=test-disk.qcow2,format=qcow2,if=virtio</code></pre>
 <p>Our own gate is: live boot (UEFI and BIOS where possible), desktop session, installer to a virtual disk, reboot into the installed system, login, network and apt, Markhor applications and Settings, screenshots from that exact image. QEMU is not real hardware — firmware, Wi-Fi and GPUs stay unproven until a person boots it on a real machine and says what happened.</p>
 <h2>This website</h2>
 <p>Static HTML generated by a Python script, Tailwind CSS compiled at build time, no framework, no CDN, no tracking. Every ISO fact on every page comes from one data file, <code>data/release.json</code>, so a checksum cannot be right on one page and stale on another. GPL-3.0, like the rest.</p>''')

# ---------- blog ----------
page("blog.html","Blog","Markhor OS development notes.",
 f'''<div class="m-sections"><section>{hero("Blog","Development notes, written when there is something to say.",
  "No schedule, no filler, no announcement of things that have not happened.")}
 <div class="card-grid sm:grid-cols-2">
  <a class="card card-link" href="blog-arm64.html">
   <p class="pill">25 December 2026</p>
   <h3 class="card-heading" style="font-size:1.2rem;margin-top:14px">Markhor OS 0.1.1 for arm64: same release, second architecture</h3>
   <p class="card-text text-sm text-msub dark:text-dsub">A UEFI arm64 ISO joins the existing 0.1.1 release after the same live-boot, install and login test in QEMU. What it is, what it is not (not a Raspberry Pi image), and the boot-menu defect we found.</p></a>
  <a class="card card-link" href="blog-0-1-1.html">
   <p class="pill">24 December 2026</p>
   <h3 class="card-heading" style="font-size:1.2rem;margin-top:14px">Markhor OS 0.1.1: smaller ISO, sane security defaults, honest platforms</h3>
   <p class="card-text text-sm text-msub dark:text-dsub">Desktop 0.1.4.1, Highlands everywhere, greeter and installer fixes, a firewall and security-only updates — and a per-platform table that says plainly which images do not exist yet.</p></a>
  <a class="card card-link" href="blog-install-proven.html">
   <p class="pill">18 December 2026</p>
   <h3 class="card-heading" style="font-size:1.2rem;margin-top:14px">The install finished, and the installed system booted</h3>
   <p class="card-text text-sm text-msub dark:text-dsub">The gap this site kept stating plainly is closed for UEFI in a virtual machine: Calamares completed, the ISO was detached, and Markhor OS booted, logged in and ran on 412 MB of RAM. What is still unproven is listed just as plainly.</p></a>
  <a class="card card-link" href="blog-introducing-markhor-os.html">
   <p class="pill">17 December 2026</p>
   <h3 class="card-heading" style="font-size:1.2rem;margin-top:14px">Introducing Markhor OS</h3>
   <p class="card-text text-sm text-msub dark:text-dsub">The desktop reached 0.1, so the distribution it was always meant to live in is being built: Debian stable, one desktop, and a first ISO that is in testing rather than in a download button.</p></a>
 </div></section></div>''')


page("blog-arm64.html","Markhor OS 0.1.1 for arm64",
 "Markhor OS 0.1.1 gained an arm64 UEFI ISO on 25 December 2026, same content as amd64, VM install test passed. Not a Raspberry Pi image; real ARM hardware untested.",
 f'''<div class="m-sections"><section>
 <p class="pill">25 December 2026 \u00b7 NXTSDEV</p>
 <h1 class="font-bold tracking-tight" style="font-size:clamp(2rem,5vw,3rem);line-height:1.1;margin-top:16px">Markhor OS 0.1.1 for arm64: same release, second architecture</h1>
 <div class="prose-m block-top">
 <p>The question after 0.1.1 was fair: only amd64, no other hardware? The desktop already shipped for four architectures, but the operating system image was amd64-only. That gap is now closed for 64-bit ARM: <code>markhor-os-0.1.1-arm64.iso</code> (1,577,863,168 bytes, 1.470 GiB) sits on the <a href="{R['links']['os_release']}">same v0.1.1 release</a> as the amd64 ISO. Same version, same content \u2014 Debian 13.8, Markhor desktop 0.1.4.1, Highlands, the same installer and security defaults \u2014 because an architecture addition is not a new version. Checksums for both images are on the <a href="downloads.html">downloads page</a>.</p>
 <h2>What it is</h2>
 <p>A UEFI-only live ISO for arm64 virtual machines and UEFI ARM systems, cross-built from scratch with debootstrap and qemu-user emulation, then put through the same gate as amd64: UEFI live boot to the desktop (399 MB RAM, 0 failed units), a full Calamares install to a blank disk, the ISO detached, installed boot, greeter with the user preselected, login, 374 MB RAM at the installed desktop, firewall and AppArmor verified, clean poweroff. All in QEMU with TCG emulation, which proves the image works and proves nothing about speed on real silicon.</p>
 <h2>What it is not</h2>
 <p><strong>Not a Raspberry Pi image.</strong> Pi boards do not boot like generic UEFI machines, and we will not claim Pi support from emulation; an experimental Pi 3/4 image is planned separately and needs real Pi hardware testing. It is also not tested on any real ARM laptop, single-board computer or Apple silicon machine. <strong>Secure Boot must be off</strong> to boot the ISO, same as amd64.</p>
 <h2>Two defects worth naming</h2>
 <p>Testing caught a real bug: the installed system dropped to a bare <code>grub&gt;</code> prompt when booted through the firmware fallback path, because Debian's signed GRUB looks for its configuration under <code>EFI/debian</code> while the installer had written it under <code>EFI/Markhor_OS</code>. Fixed, rebuilt, reinstalled, and the installed system now boots unaided; the same latent issue on amd64 is fixed in the builder for the next build. Second, the GRUB boot menu renders black on QEMU's virtio-gpu display \u2014 the default entry boots on timeout, but menu rendering on real ARM firmware is unproven, and we would rather say so than crop it out of the screenshots.</p>
 <p>Hobby project, AI-assisted coding, GPL-3.0, no warranty and no liability. Virtual machine first, backups, and please report what breaks \u2014 especially if you boot it on real ARM hardware, which is the test we cannot do from here.</p>
 </div></section>
 <section>{honest()}</section></div>''', current="blog.html")

page("blog-introducing-markhor-os.html","Introducing Markhor OS",
 "Why Markhor OS exists, what it is made of, and what is not true yet.",
 f'''<div class="m-sections"><section>
 <p class="pill">17 December 2026 · NXTSDEV</p>
 <h1 class="font-bold tracking-tight" style="font-size:clamp(2rem,5vw,3rem);line-height:1.1;margin-top:16px">Introducing Markhor OS</h1>
 <div class="prose-m block-top">
 <p>Markhor began as a desktop: a macOS-inspired environment for Linux, written in Rust for X11, built under a few stubborn rules. No dead toggles. No black or white broken spaces. Settings that are real controls, with previews and Apply and Cancel, not read-only labels. Human-readable names. Permission asked only when it is genuinely required. It reached its v0.1 release, and it lives at <a href="{GH}">github.com/mahtab2003/Markhor</a>.</p>
 <p>A desktop you install on top of someone else's distribution is always a guest. The login screen belongs to another project, a second desktop sits in the image taking space, and the first boot is somebody else's idea of a first boot. So the next step was always a distribution of its own — and the owner decision was that it would start only after the desktop's 0.1 release. That has happened, so this has started.</p>
 <h2>What Markhor OS is</h2>
 <p>A lightweight Linux distribution based on Debian stable, built from a minimal base from scratch rather than stripped out of a Debian ISO. Markhor is the only desktop, bundled and set up during installation. LightDM handles login, with Markhor customisation. Debian's own repositories provide the system and applications, because Debian does that better than a hobby project ever will, and pretending otherwise would be the first lie of many.</p>
 <p>Planned, and labelled planned until proven: a Calamares graphical installer, and our own signed APT repository carrying Markhor desktop updates, preconfigured with one source line.</p>
 <h2>What is not true yet</h2>
 <p>There is no public ISO. The first image is being built and boot-tested in a virtual machine: live session, installer to a virtual disk, reboot, login, network, apt, Settings. Until that list is actually done, the <a href="downloads.html">downloads page</a> says so, with no size, no checksum and no button — because a download page for a file that does not exist is how projects teach people not to trust them.</p>
 <p>Also not true yet: real-hardware testing, confirmed Secure Boot support, performance numbers, users, testimonials. If you see any of those claimed for Markhor OS anywhere, it did not come from us.</p>
 <h2>The name</h2>
 <p>Markhor, after the wild goat with the corkscrew horns — the desktop's name, and now the distribution's. "Mark OS" was considered and rejected: the name is already used by other software projects, including another Linux-related one, and confusion is a bad foundation. For the record, there was a dormant pre-alpha "Markhor Linux" in 2021 and NixOS 20.03 was codenamed Markhor; this project is neither, and a web search is not a legal trademark clearance.</p>
 <h2>The honest paragraph</h2>
 <p>This is a hobby project by NXTSDEV, written with AI-assisted coding, directed and tested by a human who re-tests everything himself and says plainly when it is wrong. Errors are expected. It is GPL-3.0, with no warranty and no liability. Try it in a virtual machine first, keep backups, and report what breaks — that loop is the entire quality process, and it works better than it sounds.</p>
 <p>When there is a tested ISO, this site will have its size, its SHA-256 and its known issues, all from one data file. Until then: <a href="preview.html">look at the desktop</a>, read the <a href="guides.html">guides</a>, and hold us to this page.</p>
 </div></section><section>{honest()}</section></div>''', current="blog.html")

page("blog-install-proven.html","The install finished, and the installed system booted",
 "Markhor OS 0.1 completed a full UEFI Calamares install in QEMU on 18 December 2026; the installed system booted and logged in. What was proven, and what was not.",
 f'''<div class="m-sections"><section>
 <p class="pill">18 December 2026 \u00b7 NXTSDEV</p>
 <h1 class="font-bold tracking-tight" style="font-size:clamp(2rem,5vw,3rem);line-height:1.1;margin-top:16px">The install finished, and the installed system booted</h1>
 <div class="prose-m block-top">
 <p>Until today this site said, on several pages, that install completion was <strong>not proven</strong>. That was true: the first emulated install was killed at about 38% by a restart of the build sandbox, and a second attempt died at 29% the same way. Partitioning and unpacking worked; bootloader, user creation and the installed login had never been seen working end to end. We were not going to upgrade the wording on optimism.</p>
 <p>On 18 December 2026 the same ISO \u2014 SHA-256 re-verified before the run, not a rebuilt image with the problems quietly removed \u2014 was installed in QEMU: UEFI, a blank 20 GiB SATA disk, erase-disk, a demo user. Calamares finished every job: partitioning, unpack, live and installer package removal, user creation, initramfs, bootloader. \u201cAll done.\u201d</p>
 <h2>Then the ISO came out</h2>
 <p>An installer saying \u201cdone\u201d proves little. The ISO was detached and the installed disk booted on its own: GRUB, the LightDM login screen, login as the user created in the installer, and the Markhor desktop. Measured in that installed system, not quoted from a plan:</p>
 <ul>
 <li><strong>412 MB RAM used</strong> at the desktop with a terminal open</li>
 <li><strong>0 failed systemd units</strong></li>
 <li><strong>3.4 GiB used</strong> on the ext4 root, 300 MiB EFI partition, swap plus zram</li>
 <li>Debian trixie, trixie-updates and trixie-security as the APT sources, signed by the Debian archive keyring</li>
 <li>DHCP network up, System Settings and Minder opening and rendering correctly, Calamares removed from the installed system, clean poweroff</li>
 </ul>
 <p>Screenshots from that exact run are on the <a href="preview.html">preview page</a>, and the full test record lives in the distribution repository.</p>
 <h2>What is still not proven</h2>
 <p>Just as plainly: <strong>BIOS-mode install</strong> (BIOS live boot only), <strong>real hardware</strong> \u2014 Wi-Fi, GPU, sound, suspend \u2014 <strong>apt over the internet</strong> (the test guest had DHCP but no proven way out), and a virtio-blk install target. <strong>Secure Boot must be off</strong>, by design. The installed greeter asks you to type your username and shows \u201cen_US.utf8\u201d in its top bar; both are recorded as known issues, not hidden. Emulation timing is meaningless, so no install-time number is claimed here.</p>
 <p>That was 0.1; it has since been superseded by <a href="blog-0-1-1.html">0.1.1</a>, and public sharing of the 0.1 image has been closed. The current ISO and checksum are on the <a href="downloads.html">downloads page</a>. The next real gate is a person booting this on actual hardware and saying what happened. If that is you: virtual machine or spare machine first, backups, and please report what breaks.</p>
 </div></section>
 <section>{shot(*SHOTS[10])}</section>
 <section>{shot(*SHOTS[12])}</section>
 <section>{honest()}</section></div>''', current="blog.html")

page("blog-0-1-1.html","Markhor OS 0.1.1",
 "Markhor OS 0.1.1 released 24 December 2026: desktop 0.1.4.1, Highlands everywhere, security defaults, measured size and RAM, and an honest per-platform table.",
 f'''<div class="m-sections"><section>
 <p class="pill">24 December 2026 \u00b7 NXTSDEV</p>
 <h1 class="font-bold tracking-tight" style="font-size:clamp(2rem,5vw,3rem);line-height:1.1;margin-top:16px">Markhor OS 0.1.1: smaller ISO, sane security defaults, honest platforms</h1>
 <div class="prose-m block-top">
 <p>Markhor OS 0.1.1 is released: Debian 13.8 with Markhor desktop 0.1.4.1, on <a href="{R['links']['os_release']}">GitHub Releases</a>. The ISO is 1,614,348,288 bytes (1.503 GiB), SHA-256 <code>{R["iso_sha256"]}</code> — verify it on the <a href="downloads.html">downloads page</a> before booting anything.</p>
 <h2>What changed</h2>
 <ul>
 <li><strong>Highlands everywhere:</strong> the desktop default wallpaper now covers the boot menu, splash, login screen, live session and installed desktop.</li>
 <li><strong>Greeter fixed:</strong> your user is shown and preselected at login — type only the password — and the top bar shows a human-readable date instead of a raw locale code.</li>
 <li><strong>Splash and installer:</strong> Plymouth gained a real progress line; Calamares gained a light Markhor sidebar with readable contrast, partition bars, a screenshot slideshow and real links.</li>
 <li><strong>Package audit:</strong> duplicate Evince, mpv, Ristretto and KDE System Settings dropped; Mousepad, Blueman, GParted and ffmpeg kept because something real needs them. Live packages 1,342 to 1,289; ISO 1.52 GiB to 1.503 GiB.</li>
 </ul>
 <h2>Security defaults, verified — not marketing</h2>
 <p>0.1.1 turns on an nftables firewall with default-deny incoming (loopback, established replies, ICMP and mDNS excepted), automatic updates from Debian's security suite only, and AppArmor in the installed system. There is no SSH server and no telemetry. Each was checked in the installed virtual machine, including the listening-socket list: only CUPS, on localhost. These are sane desktop defaults, not a hardened system, and this post is not claiming one.</p>
 <h2>The number that went up</h2>
 <p>RAM at the installed desktop, terminal open, in QEMU: <strong>453 MB, up from 412 MB in 0.1</strong>. The newer desktop and the new services cost memory. The ISO got smaller and the running system got slightly heavier; both facts are on the downloads page, because publishing only the flattering one is how numbers stop meaning anything.</p>
 <h2>Platforms, honestly</h2>
 <p>0.1.1 is an amd64 ISO. There is no arm64 or Raspberry Pi image yet: both are planned next, and neither will be published until it passes real testing — for the Pi, that means real Pi hardware, not emulation. i386 and armhf get the desktop .deb only; Debian 13 has no i386 kernel or installer at all, so no honest i386 image exists to build. The full table is on the <a href="downloads.html">downloads page</a>.</p>
 <h2>Still not proven</h2>
 <p>BIOS-mode installation, real hardware (Wi-Fi, GPU, sound, suspend), apt over the internet from the live session. <strong>Secure Boot must be off</strong> to boot the ISO. Proven on the final image: UEFI live boot, a full Calamares install, installed boot and login, BIOS live boot, and the security defaults above. Screenshots are on the <a href="preview.html">preview page</a>; the test record is in the repository.</p>
 <p>Hobby project, AI-assisted coding, GPL-3.0, no warranty and no liability. Virtual machine or spare machine first, backups, and please report what breaks.</p>
 </div></section>
 <section>{shot(*SHOTS[10])}</section>
 <section>{shot(*SHOTS[12])}</section>
 <section>{honest()}</section></div>''', current="blog.html")

# ---------- contributing / donate / faq / licence / 404 ----------
page("contributing.html","Contributing","How to help Markhor OS: test on real hardware, report bugs precisely, code, themes, docs.",
 f'''<div class="m-sections"><section>{hero("Contributing","The most useful contribution is a precise bug report.",
  "A young distribution does not need cheerleaders. It needs people who boot it on hardware we do not own and say exactly what happened.")}
 <div class="card-grid sm:grid-cols-2 lg:grid-cols-3">
  {card("cpu","Test on real hardware","Firmware, Wi-Fi, GPU, suspend, trackpad, sound. A virtual machine proves none of these, and we will keep saying so until people like you have.")}
  {card("file-text","Report precisely","Hardware model, what you did, what you expected, what happened, a screenshot. 'Looks broken' is a mood; 'Dock reserves a band at 1366x768, compositor off' is a fix.")}
  {card("terminal","Code","The desktop is Rust and public on GitHub, and so is the distribution: build script, package list and test record, all on the dev branch.")}
  {card("palette","Themes and wallpapers","Themes are token files. A good theme with measured contrast in light and dark is a real contribution.")}
  {card("book","Documentation","If a guide here confused you, that is a documentation bug with a known reproduction: you. Tell us where you stopped.")}
  {card("globe","Translation","Human-readable names are a project rule. Translations that keep that rule are welcome as the desktop's language support matures.")}
 </div></section>
 <section><div class="prose-m"><h2>House rules</h2><ul>
  <li>Claims need proof: a test, a screenshot, a measurement. Fixture success is not live proof.</li>
  <li>No dead toggles, no broken spaces, no hard-coded values where a token belongs.</li>
  <li>AI-assisted code is normal here and must be reviewed and tested like any other code — more carefully, if anything.</li>
  <li>All repositories work on the <code>dev</code> branch.</li>
  <li>Demo users in screenshots. Never a real person's name, account or photo.</li></ul>
  <p>Start at <a href="{ISSUES}">the desktop issue tracker</a>. There is no CLA, no foundation and no swag; there is a GPL-3.0 licence and a changelog that will credit you.</p></div></section></div>''')

page("donate.html","Donate","Support Markhor OS — donation links are not set up yet, and this page will not invent them.",
 f'''<div class="m-sections"><section>{hero("Donate","Thank you. There is nowhere to send money yet.",
  "Donation links are the project owner's to supply, and none have been set up. This page exists so that when they are, they appear in one place — and so that nobody is ever sent to a link we invented to make a page look finished.")}
 <div class="block-top"><div class="card card-flow">
  <span class="icon-chip">{icon("heart",20)}</span>
  <h3 style="font-size:1.15rem">Links coming</h3>
  <p class="text-msub dark:text-dsub">{'Donation options: ' + ', '.join(R["donate_links"]) if R["donate_links"] else "No donation provider, account or link exists for Markhor OS today. If you find one claiming to be us, it is not us. When the owner sets one up, it will be listed here and nowhere else first."}</p>
 </div></div></section>
 <section><h2 class="font-bold tracking-tight" style="font-size:1.8rem">What helps more than money right now</h2>
 <div class="card-grid sm:grid-cols-2 lg:grid-cols-3">
  {card("cpu","A hardware report","One careful report from a real laptop is worth more than a donation at this stage.","contributing.html")}
  {card("users","An honest review","Say what is good and what is broken. Both halves, please — praise alone does not fix a Dock.")}
  {card("package","Support Debian","Markhor OS is mostly Debian. The Debian Project's own donation page is the right place to fund the base this stands on.")}
 </div>
 <div class="prose-m block-top"><p>Markhor OS will stay free software under the GPL-3.0 either way. There is no paid edition, no feature held back, and no plan for one. Donations, when they exist, will buy time and test hardware — not access.</p></div>
 </section></div>''')

FAQS = [
 ("Is there a download yet?", f"Yes: Markhor OS {R['version']}, released {R['release_date']}, from GitHub Releases. {R['status_detail']} The <a href='downloads.html'>downloads page</a> carries the file, size, SHA-256 and known issues."),
 ("Is Markhor OS Debian?", "No. It is based on Debian stable and uses Debian's repositories, and it is not Debian, nor affiliated with or endorsed by the Debian Project. Debian's name and logo are theirs; the markhor is ours."),
 ("Is it macOS? Will my Mac apps run?", "No, and no. Markhor is an original, macOS-inspired desktop for Linux. It is not affiliated with Apple, contains no Apple code or artwork, and runs Linux applications from Debian."),
 ("Why X11 and not Wayland?", "Because the desktop is written for X11 and works there today, including with the compositor off. A Wayland port is not promised and has no date. Honest scope beats a roadmap graphic."),
 ("How light is it, in numbers?", "Measured in QEMU and printed with conditions: 453 MB RAM at the installed desktop with a terminal open (0.1 was 412 MB), 3.4 GiB installed, 1.503 GiB ISO. Emulation boot times are meaningless, so none are claimed."),
 ("What hardware do I need?", "64-bit x86 (amd64) for the ISO; arm64 and Raspberry Pi images are planned next, i386 and armhf get the desktop .deb only — see the downloads page table. No minimum specification is claimed beyond that. Test in a virtual machine first."),
 ("Does Wi-Fi work? What about non-free firmware?", "Unproven on real hardware. Non-free firmware inclusion is an explicit, documented decision in the release notes, because working Wi-Fi and a purely free image genuinely conflict. Check the release you download."),
 ("Secure Boot?", "For the current 0.1.1 ISO, yes — its live GRUB is unsigned, and the installed system gets Debian's signed shim and GRUB. The next release's live chain is signed the same way (Debian shim, GRUB and kernel, no key enrollment) and was proven with Secure Boot on in QEMU for both amd64 and arm64 on 26 December 2026; real-firmware testing is still outstanding, and 0.1.1 itself is unchanged."),
 ("Who writes this? Is it AI?", "NXTSDEV, as a hobby, with AI-assisted coding — directed, reviewed and re-tested by a human who rejects work that fails his own tests. The running system contains no AI assistant and no telemetry."),
 ("What does no warranty mean in practice?", "GPL-3.0, provided as-is. If it eats a partition, that is genuinely awful and genuinely not compensable. Backups, a virtual machine first, and a spare disk are the whole safety story."),
 ("Can I install the desktop without the distribution?", f"Yes — that came first. The Markhor desktop is at <a href='{GH}'>github.com/mahtab2003/Markhor</a>, currently v{R['desktop_version']}, with .deb packages for amd64, arm64, armhf and i386 in its releases."),
 ("Where is the distribution source?", f"Public, GPL-3.0, at <a href='{R['links']['os_github']}'>github.com/mahtab2003/MarkhorOS</a> on the dev branch, including the build script, package list, test record and screenshots."),
 ("How do I get support?", f"There is no support desk. <a href='{ISSUES}'>GitHub issues</a> is the channel, and a precise report gets the best response a hobby project can give."),
]
page("faq.html","FAQ","Honest answers about Markhor OS: downloads, Debian, hardware, AI-assisted coding, warranty.",
 f'''<div class="m-sections"><section>{hero("FAQ","Questions, answered without marketing.",
  "Several answers are 'not yet' or 'unmeasured'. Those are the true ones.")}
 <div style="display:grid;gap:16px;margin-top:32px">
 {''.join(f'<details class="card faq"><summary>{q}<span class="faq-chev">{icon("chevron-right",18)}</span></summary><p class="text-msub dark:text-dsub" style="margin-top:12px;line-height:1.7">{a}</p></details>' for q,a in FAQS)}
 </div></section><section>{honest()}</section></div>''')

page("licence.html","Licence & credits","GPL-3.0 for Markhor OS code and site; Debian packages keep their own licences; trademark honesty.",
 f'''<div class="m-sections"><section>{hero("Licence &amp; credits","Free software, with the boundaries drawn properly.",
  "Our work is GPL-3.0. Other people's work stays other people's, under their licences, and this page says which is which.")}
 <div class="prose-m block-top">
 <h2>Ours: GPL-3.0</h2>
 <p>The Markhor desktop, the Markhor OS distribution code and configuration, this website, the Markhor logo, wallpapers and screenshots are free software under the <strong>GNU General Public License, version 3</strong> (GPL-3.0, desktop artwork GPL-3.0-or-later), © NXTSDEV. You may use, study, share and modify them under that licence; the full text is in the <code>LICENSE</code> file in each repository.</p>
 <p>The GPL also carries the warranty position, and we mean it: <strong>no warranty, no liability</strong>, to the extent permitted by law.</p>
 <h2>Debian and the packages in the image</h2>
 <p>Debian packages keep their own licences — GPL, LGPL, BSD, MIT, Apache and others — with copyright files in <code>/usr/share/doc/</code> on an installed system. Nothing in Markhor OS relicenses them. Any non-free firmware included in a given image is under its vendor's terms and is documented in that release's notes.</p>
 <h2>Components</h2>
 <ul><li><strong>Debian</strong> — the base system and repositories. Debian is a trademark of Software in the Public Interest, Inc.</li>
 <li><strong>Linux kernel</strong> — GPL-2.0 with the syscall exception. Linux is a trademark of Linus Torvalds.</li>
 <li><strong>LightDM</strong>, <strong>Calamares</strong> (installer), <strong>X.Org</strong> — under their respective free licences.</li>
 <li><strong>Inter</strong> typeface — SIL Open Font License.</li>
 <li><strong>Icons on this site</strong> — a Lucide subset (ISC) plus matching original stroke icons.</li>
 <li><strong>Tailwind CSS</strong> — MIT, build time only; no CDN, no tracking.</li></ul>
 <h2>Trademarks and affiliation</h2>
 <p>Based on Debian. Markhor OS is not Debian and is not affiliated with or endorsed by the Debian Project. Markhor is macOS-inspired in shape only: not affiliated with Apple Inc., no Apple code, artwork or logos. macOS is a trademark of Apple Inc.</p>
 <h2>Privacy</h2>
 <p>This website is static files. No analytics, no cookies, no accounts, no forms. Your light/dark choice is stored in your own browser and sent nowhere. Markhor OS itself contains no telemetry to us; package downloads go to your Debian mirror under Debian's policies.</p>
 </div></section></div>''')

page("404.html","Page not found","That page does not exist on the Markhor OS site.",
 f'''<div class="m-sections"><section style="text-align:center;padding-block:40px">
  <div class="flex justify-center">{logo(72)}</div>
  <h1 class="font-bold tracking-tight" style="font-size:clamp(2rem,5vw,3rem);margin-top:20px">This trail ends here.</h1>
  <p class="text-msub dark:text-dsub" style="margin:14px auto 0;max-width:32rem;line-height:1.65">The page you asked for does not exist — possibly it never did, which on a young project is the likeliest explanation.</p>
  <div class="flex flex-wrap justify-center" style="gap:12px;margin-top:26px">
   <a class="btn btn-primary" href="index.html">{icon("home",16)}Home</a>
   <a class="btn btn-ghost" href="downloads.html">{icon("download",16)}Downloads</a>
   <a class="btn btn-ghost" href="guides.html">{icon("book",16)}Guides</a></div>
 </section></div>''')

# ---------- sitemap.xml + robots.txt (generated, never hand-maintained) ----------
def lastmod(fname):
    """Date the page last changed in git; today for a page not committed yet."""
    try:
        d = subprocess.run(["git", "log", "-1", "--format=%cs", "--", fname],
                           cwd=ROOT, capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:
        d = ""
    return d or datetime.date.today().isoformat()

urls = "\n".join(
    f"  <url><loc>{html.escape(page_url(f))}</loc><lastmod>{lastmod(f)}</lastmod></url>"
    for f in PAGES if f != "404.html")
(ROOT / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    f"{urls}\n</urlset>\n")
(ROOT / "robots.txt").write_text(
    "# Markhor OS — static site, everything here is public on purpose.\n"
    "User-agent: *\nAllow: /\n\n"
    f"Sitemap: {SITE}/sitemap.xml\n")

print("built", len(list(ROOT.glob('*.html'))), "pages,",
      len([f for f in PAGES if f != "404.html"]), "sitemap URLs")
