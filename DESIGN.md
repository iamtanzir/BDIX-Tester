---
name: BDIX Tester
description: Network-aware BDIX server tester — dark control-panel dashboard, strict live verification, ISP-aware filtering
colors:
  night-canvas: "#0e1116"
  night-top: "#202941"
  panel: "#161b24"
  panel-raised: "#1c2330"
  row-hover: "#1a2230"
  notice-bg: "#131a26"
  ink: "#e6e9ef"
  button-ink: "#ffffff"
  muted: "#929bad"
  lead: "#c6cedd"
  notice-ink: "#c8d3e2"
  chip-ink: "#d8e2f3"
  hero-blue: "#7ce7ff"
  gradient-mid: "#b8c8ff"
  gradient-pink: "#ff8abf"
  filter-active-ink: "#cfc6ff"
  verified-green: "#2fbf71"
  blocked-red: "#ef476f"
  failed-amber: "#ffd166"
  warn-line: "#59481b"
  warn-bg: "#241e11"
  warn-ink: "#f4d98b"
  pending-dot: "#3a4457"
  ftp-bg: "#123a2c"
  ftp-ink: "#4ade9c"
  movie-bg: "#3a2312"
  movie-ink: "#f0a35e"
  tv-bg: "#33172a"
  tv-ink: "#f06ea6"
  movietv-bg: "#2c1a3a"
  movietv-ink: "#c48cf5"
  link-blue: "#4cc9f0"
  accent-violet: "#7c5cff"
  accent-deep: "#5a3ee0"
  line: "#232b3a"
  line-strong: "#2a3242"
typography:
  display:
    fontFamily: "'Segoe UI', system-ui, -apple-system, Roboto, Arial, sans-serif"
    fontSize: "clamp(2rem, 5vw, 3.2rem)"
    fontWeight: 700
    lineHeight: 1.12
    letterSpacing: "-0.02em"
  lead:
    fontFamily: "'Segoe UI', system-ui, -apple-system, Roboto, Arial, sans-serif"
    fontSize: "0.98rem"
    lineHeight: 1.65
  body:
    fontFamily: "'Segoe UI', system-ui, -apple-system, Roboto, Arial, sans-serif"
    fontSize: "0.86rem"
  stat:
    fontSize: "1.5rem"
  label:
    fontSize: "0.82rem"
  caption:
    fontSize: "0.8rem"
  microcopy:
    fontSize: "0.77rem"
  footnote:
    fontSize: "0.75rem"
  chip:
    fontSize: "0.74rem"
  eyebrow:
    fontSize: "0.72rem"
  badge:
    fontSize: "0.7rem"
rounded:
  xs: "3px"
  bar: "4px"
  sm: "8px"
  input: "9px"
  md: "10px"
  lg: "12px"
  pill: "999px"
spacing:
  xs: "0.35rem"
  sm: "0.55rem"
  md: "0.75rem"
  lg: "1.25rem"
components:
  button-primary:
    backgroundColor: "linear-gradient(135deg, {colors.accent-violet}, {colors.accent-deep})"
    textColor: "{colors.ink}"
    rounded: "{rounded.md}"
    padding: "0.65rem 1.3rem"
  button-ghost:
    backgroundColor: "{colors.panel-raised}"
    textColor: "{colors.ink}"
    rounded: "{rounded.md}"
    padding: "0.65rem 1.3rem"
  card:
    backgroundColor: "{colors.panel}"
    textColor: "{colors.ink}"
    rounded: "{rounded.lg}"
    padding: "0.55rem 1.15rem"
  filter-btn:
    backgroundColor: "{colors.panel-raised}"
    textColor: "{colors.ink}"
    rounded: "{rounded.md}"
    padding: "0.34rem 0.75rem"
  visit-link:
    backgroundColor: "{colors.panel-raised}"
    textColor: "{colors.link-blue}"
    rounded: "8px"
    padding: "0.2rem 0.65rem"
---

# Design System: BDIX Tester

<!-- Agent-drafted during impeccable document (scan mode) on 2026-12-11
     from web/index.html (CSS custom properties + components) and
     rendered checks. Qualitative language (North Star) is agent-chosen
     pending owner review; tokens above are scanned from code. -->

## Overview

**Creative North Star: "The Network Control Panel"**

A dark, instrument-like panel for answering one question fast: *which
BDIX servers respond from my network right now?* Flat near-black
surfaces, hairline borders instead of shadows, and colour reserved for
state (green verified / red blocked / amber failed) and category. The
hero is intentionally product-facing — confirmed by the owner on
2026-12-11: no "self-hosted, ad-free test" dev jargon on the real
site; the headline promises responding servers, and the network
selector + detection note carry the honesty.

**Pinned-brief exception (owner-confirmed 2026-12-11).** The eyebrow
kicker above the headline and the gradient text inside the H1 are
deliberate brand treatment the owner explicitly asked to keep
("ai design ta valo clo, aiti rakho"). They override the craft-floor
defaults against kickers/gradient text. Do not remove them without
owner approval; every other craft-floor rule still applies.

**Key Characteristics:**

- Near-black canvas `#0e1116` with two flat panel tones and 1px
  hairline borders; depth is tonal, not shadowed.
- System font stack only — zero webfonts, zero external assets; the
  page works fully offline once loaded.
- State colour is semantic and scarce: green/red/amber mean
  verified/blocked/failed and nothing else anywhere in the UI.
- Violet→deep-violet gradient is reserved for the single primary
  action (and the pinned headline treatment).

## Colors

### Primary

- **Accent Violet** (#7c5cff → #5a3ee0 gradient): the primary test
  button and the active filter ring. One action per view gets it.
- **Link Blue** (#4cc9f0): server links and focus-adjacent accents.

### State (semantic, never decorative)

- **Verified Green** (#2fbf71): a server that just passed a strict
  check. **Blocked Red** (#ef476f): reachable but refused (401/403).
  **Failed Amber** (#ffd166): no usable response.

### Neutral

- **Night Canvas** (#0e1116) page background (radial lift to #202941
  at the top), **Panel** (#161b24) cards/table, **Panel Raised**
  (#1c2330) header/hover/raised controls.
- **Ink** (#e6e9ef) primary text, **Lead** (#c6cedd) hero copy,
  **Muted** (#929bad) secondary text.
- **Line** (#232b3a) hairlines at rest, **Line Strong** (#2a3242) on
  interactive controls.

### Category badges

FTP green-tint, Movie orange-tint, TV pink-tint, Movie+TV violet-tint —
tinted dark fills with light text of the same family (never gray text
on colour).

### Named Rules

**The State-Colour Rule.** Green/red/amber only ever mean
verified/blocked/failed. **The One-Action Rule.** The violet gradient
belongs to the single primary action; everything else is flat panel.

## Typography

**Display / Body:** one system stack
(`'Segoe UI', system-ui, -apple-system, Roboto, Arial, sans-serif`)
at every size — the offline/no-webfont constraint is the brand.

### Hierarchy

- **Display** (clamp 2rem–3.2rem, 700, 1.12, -1.2px tracking):
  the H1, including the pinned gradient span.
- **Lead** (0.98rem/1.65, #c6cedd): hero explanation under the H1.
- **Body/table** (0.86rem): server rows; numbers in the ping column.
- **Label** (0.72–0.82rem, 600–800, uppercase + letter-spacing):
  eyebrow, table headers, card captions, chips.

## Layout

- Centered column, max-width 1120px, 1rem side padding, generous top
  rhythm; hero → network bar → actions → stat cards → progress →
  toolbar → full-width table.
- Network bar and notice are centred, max-width ~820–900px, wrapping
  on small screens; the select is the manual ISP override.
- Table columns collapse below 720px (`hide-sm` on network/type/ping);
  server name, status, and link always remain.
- CLI surface (same product, terminal): fixed-width table, colour
  only on the verdict word; reports reuse the state colours on white.

## Elevation & Depth

Tonal layering only: canvas < panel < panel-raised, separated by
1px hairlines. No drop shadows ship in the dashboard. The primary
button hover lifts 1px and brightens; the progress bar is a flat
violet→blue fill. (CLI/HTML-report surfaces: flat white cards.)

## Shapes

- Radii: 9px inputs, 10px buttons, 12px cards/table, pill badges and
  chips. Borders 1px everywhere at rest.
- Status squares are 10px/4px-radius chips before the status word —
  shape reinforces colour, never colour alone.

## Components

- **Primary button:** violet gradient, white text, hover brightens +
  lifts 1px, disabled grays out with a wait cursor.
- **Ghost/retest button:** flat Panel Raised with Line Strong border.
- **Network select + search input:** Panel Raised, Line Strong
  border, violet focus outline (`outline: 2px solid accent`).
- **Stat cards:** flat panel, 12px radius; big numeral in the state
  colour, uppercase caption below.
- **Filter buttons:** small flat pills; active gets violet border and
  light-violet text. Known gap: below the 40px touch-target floor —
  fix opportunistically, never by shrinking text.
- **Server table:** hairline row separators, hover row lifts to
  Panel Raised; status cell = coloured square + word (Verified /
  Blocked / Failed / Waiting).
- **Connection panel:** flat panel with a 4-column metric grid (auto-fit,
  min 130px); each metric is a Panel Raised tile with an uppercase
  caption and one bold value. Long values (ISP, location) wrap onto a
  second line with the full text plus a hover `title` — never truncated
  to an ellipsis. Ping/Jitter are measured to the dashboard server;
  Download/Upload are client-side estimates against Cloudflare's speed
  endpoints and say so in the note under the grid.
- **ISP benefits list:** auto-fill grid of flat cards, one per ISP-owned
  server, each with the category badge and a Visit chip; the summary line
  states how many servers match the detected/selected ISP.
- **Visit link:** small bordered chip per row, opens the server in a
  new tab with `rel="noopener noreferrer"`.

## Do's and Don'ts

- **Do** keep the pinned eyebrow + gradient headline (owner-confirmed
  brand treatment, 2026-12-11) — brief wins over craft-floor defaults.
- **Do** keep product-facing hero copy; no "self-hosted/ad-free test"
  dev phrasing on the real site (owner rejected it 2026-12-11).
- **Do** reserve green/red/amber for state, violet gradient for the
  one primary action.
- **Do** verify rendered results at phone and desktop widths after
  any UI edit, and run `impeccable detect` on changed UI files.
- **Don't** load webfonts, CDNs, ads, or trackers — offline-first.
- **Don't** nest cards, add a second navigation for the same
  destination, or tint body text gray on coloured fills.
- **Don't** call a server verified on a banner, redirect chain, or
  non-2xx/3xx response — strict checks only (see PRODUCT.md).
