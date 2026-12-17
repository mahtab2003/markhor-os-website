# Markhor OS website

Static site for Markhor OS — a lightweight Linux distribution based on
Debian stable, with the [Markhor desktop](https://github.com/mahtab2003/Markhor)
(macOS-inspired, Rust, X11, by NXTSDEV) as its native desktop.
Separate site from the desktop's own website: one site for each.

## ISO facts: edit ONE file

`data/release.json` is the single source of truth for status, version,
ISO filename/size/SHA-256, download link, known issues, tested list,
previous releases and donation links. Leave a field `null` until it is
real and verified — every page then says so honestly. After editing:

```sh
npm run build
```

## Build

```sh
npm install
npm run build     # python3 build.py (18 pages), then Tailwind CSS v4 CLI -> assets/site.css
python3 qa/check.py   # links, alt text, no emoji, no owner name, contrast >= 4.5:1
python3 qa/shots.py   # headless Chromium screenshots 1440/768/390, dark, drawer
```

No server, framework, CDN or tracking. `build.py` writes plain HTML into
the repository root with relative links, so **GitHub Pages can serve the
`dev` branch root directly** (Settings -> Pages -> Deploy from a branch ->
`dev` / `/ (root)`; `.nojekyll` included). Built HTML and
`assets/site.css` are committed, so Pages needs no build step.

## Design

The desktop's own tokens (documented at the top of `src/input.css`),
shared with the desktop site: ONE shell (`--shell: 72rem`) on every page
including header and footer, one card padding (24px), one card gap (16px),
one section gap, off-canvas mobile drawer (backdrop, close, Escape, focus
trap, aria), light/dark toggle with flipping logo. SVG icons only, no
emoji. Deviation: primary button stays `#0060c9` in dark mode — white on
the dark accent `#0a84ff` is only 3.65:1.

## Truth rules

No invented downloads, users, testimonials, performance numbers, dates or
donation links. Planned things are marked planned. Screenshots are real
desktop proof shots with a demo user, each visually inspected; ISO
screenshots are added only once the ISO is boot-tested. Hobby project,
AI-assisted coding, errors expected, no warranty, no liability.

## Licence

GPL-3.0 (see LICENSE). Logo and screenshots GPL-3.0-or-later, NXTSDEV.
Lucide icons ISC. Tailwind MIT (build time). Based on Debian; not Debian,
not affiliated with the Debian Project or Apple Inc.
