# Connector Catalog, DESIGN.md

Public fx-studio custom connector catalog. Design created from scratch for fx-studio (2026-12-26). The public page shows no risk or warning labels. Safety lives in the mechanism.

## Identity: Archive Ledger (Arsip Rapi)

A tidy parts archive: warm manila paper canvas, clean white stock cards,
ink borders, mono catalog labels, one safety orange action color, and
Pasar Rempah Nusantara category hues (fx chose B, 2026-12-26): one
category, one hue family, tint monogram with dark same-family letters,
category label, active pill, drawer label, and 5px row left edge. Distinct
from LarisYuk dark teal glass and from the aurora core fx-studio brand.
Light first for phone readability in bright daylight. Clean and inviting,
no hazard, caution, or warning styling anywhere public.

## Color tokens

| Token | Hex | Role |
| --- | --- | --- |
| bg-canvas | #F5F3EE | page background, manila paper |
| surface-card | #FFFFFF | card, drawer, header |
| surface-sunken | #EAE5DE | search field, chip, prompt preview well |
| info-surface | #FAF7F2 | calm info rows, official check line |
| ink-primary | #111110 | text, titles, 2px structural borders |
| ink-muted | #666560 | metadata, helper text (5.26:1 on canvas) |
| accent-action | #C2410C | copy button, active filter, focus ring |
| accent-bright | #D9531E | large marks and hover only, never small text |
| on-accent | #FFFFFF | text on accent-action (5.18:1) |
| border-soft | #DDD9D0 | card inner dividers |

Category hues, tint / ink: AI Model #FEE2E2/#991B1B, Data Publik
#FFEDD5/#9A3412, Database #FEF9C3/#854D0E, Developer #ECFCCB/#3F6212,
Email #CCFBF1/#134E4A, Hosting & Deploy #CFFAFE/#155E75, Marketplace
#E0E7FF/#3730A3, Pembayaran #F3E8FF/#6B21A8, Pengiriman #FCE7F3/#701A75,
Produktivitas #F5F5F4/#292524, WhatsApp & Pesan #FED7AA/#7C2D12.
Measured contrast: monogram minimum 6.38:1, category label on white
minimum 6.85:1, on canvas minimum 6.18:1, action white on #C2410C
5.18:1. Never return to hash-of-name monogram colors: color without
meaning reads monotonous and tires the eye.

Removed after owner correction: all risk colors, warning amber, hazard
tints, caution banner yellow. Do not reintroduce them public side.

## Typography

Google Fonts, all free, discussed and measured as rendered: Fredoka 600 display only (fx chose option 4, 2026-12-26), Plus Jakarta Sans
400/600/700/800 body and UI, JetBrains Mono 500/700 labels, metadata,
monogram, prompt preview. Trio kept, Newsreader and Inter alternatives
discarded, they flatten Archive Ledger character.
Fallback stacks are mandatory per role, CSS variables --font-display,
--font-body, --font-mono. Display falls back to Plus Jakarta Sans then
system sans, never a bare display family: a bare family with no generic fallback drops
to browser default serif when the webfont fails, proven in redesign
screenshots. Preconnect fonts.googleapis.com and fonts.gstatic.com
crossorigin, display=swap, font-synthesis none.
Hero 25px/1.05 mobile, clamp 26 to 40px desktop, text-wrap balance.
Directory row name 15.5px/1.25 weight 800, description 13px/1.35 one line
ellipsis, metadata mono 10.5px uppercase letter spacing 0.02em.
Search input stays 16px so iOS does not auto zoom on focus.

## Page layout, top to bottom

1. Sticky header 64px, white, 2px ink bottom border. Left: fx-studio mark
   plus "Katalog Konektor". Right: real total from data, for example
   "24 konektor", never a hardcoded number.
2. Hero, padding 32px 16px mobile. Headline, one line subheadline, then a
   calm info line on info-surface: official check invitation (copy below).
   This is an invitation row, not a warning banner.
3. Search and filter bar, sticky under header. Search field min height
   48px, instant filter as you type, real result count text updates,
   for example "Menampilkan 9 dari 24 konektor".
4. Catalog grid: 1 column mobile, 2 columns from 640px, 3 columns from
   1024px, gap 16px, max width 1200px.
5. Footer: short about line, link to request a connector if a real route
   exists, fx-studio credit. No disclaimer wall.

## Card anatomy, top to bottom

1. Top row: category label left (mono uppercase), cost info right
   (mono, plain words, see copy). Cost is information, not a badge alarm.
2. Title 18px. Description max 2 lines, plain benefit language.
3. One calm trust chip on surface-sunken: "Prompt ditinjau, tes baca dulu".
   Show a trust signal only when it is true for that connector in the data.
   Never print a verified claim the review did not earn.
4. Primary button full width, 48px, accent-action: "Salin prompt setup".
   Tapping the card body opens detail. The button copies without opening.

## Filters

Category, cost, and sort only. No risk filter public side.
Desktop: horizontal bar, dropdowns or pill groups, sort "Terbaru" or
"Nama A sampai Z". No most copied sort unless real copy counts exist.
Mobile: sticky bottom trigger "Filter (2 aktif)" opens a bottom sheet,
each option min height 48px, apply is instant, close returns focus.
Active filters show as removable tags with an x. "Reset semua" appears
only when a filter is active. Search, filter, and count always agree:
the count is the filtered backend or dataset truth, never a client hide.

## Detail drawer

Bottom sheet on mobile (max height 92dvh, drag handle), right drawer
480px on desktop. Backdrop tap, Esc, swipe down, or close button closes.
Focus moves into the drawer on open and returns to the card on close.
Sections in order:

1. Header: name, category, cost info, close button 48px.
2. "Bisa bantu apa": 3 to 5 plain benefit bullets. Functional language
   only, no read or write capability matrix public side.
3. Calm info rows on info-surface, icon plus short line each:
   Prompt ditinjau. Host terverifikasi, with the real domain shown.
   Cakupan seperlunya, akses dibatasi sesuai tugas. Mulai dari tes baca
   dulu, prompt meminta agent mencoba yang aman dulu. Biaya, plain cost
   line. Konektor resmi, link when an official one exists, otherwise
   "Belum ada versi resmi, makanya versi custom ini dibuat."
4. "Cara pakai", 3 numbered steps: salin prompt, tempel ke agent kamu,
   lalu ikuti arahan agent. Bila butuh API key, agent akan memberi
   halaman isian aman, isi di sana. There is no key field on this site
   and the prompt never asks for a secret in chat. Wording stays a
   helpful step, not a warning box.
5. Prompt preview: mono, surface-sunken, scrollable, max height 240px,
   exactly the text that will be copied. No secret placeholder inside.
6. Sticky bottom primary button 52px: "Salin prompt setup".

## Micro-interactions, real actions only

Search focus: border to 2px ink, background white, 100ms ease-out.
Filter pill: stamp press, scale 0.98 then settle, 150ms.
Drawer: slide plus backdrop fade, 250ms cubic-bezier(0.16, 1, 0.3, 1).
Copy: button turns ink, text "Tersalin, tempel ke agent kamu", check
icon, holds 2s, then returns. Copy failure shows a real fallback:
preview text selected for manual copy, with honest wording.
prefers-reduced-motion: transforms off, opacity only.
Keyboard: visible focus ring accent-action 2px offset 2px on search,
pills, cards, buttons, drawer close. Cards reachable and openable by Enter.

## Mobile rules

Tap targets min 48px. Single column. Copy button thumb reachable on card
and sticky in drawer. Text readable at half brightness: ink on canvas is
17:1, muted stays at or above 4.5:1. No horizontal scroll at 360px.

## Bahasa Indonesia copy, casual

Headline: "Sambungkan alat favoritmu ke agent, tanpa ribet."
Subheadline: "Pilih konektor, salin prompt setup, tempel ke agent kamu.
Selesai."
Official check line: "Sudah cek konektor resmi di agent kamu? Kalau sudah
ada, pakai yang resmi. Katalog ini buat yang belum ada."
Trust chip: "Prompt ditinjau, tes baca dulu"
Cost words: "Gratis", "Gratis, ada batas", "Berbayar",
"Pakai API key sendiri"
Copy button: "Salin prompt setup"
Copied: "Tersalin, tempel ke agent kamu"
Secure key step: "Kalau diminta API key, agent kamu akan membuka halaman
isian aman. Isi di halaman itu ya, bukan di chat."
Empty state: "Belum ada yang cocok. Coba kata lain, atau reset filter."
Empty action: "Reset semua filter"
Loading: "Memuat katalog konektor..." with skeleton cards in card shape.

## Design decisions

Apply: Archive Ledger identity after rename, manila and ink and orange,
Fredoka plus Plus Jakarta Sans plus JetBrains Mono, single calm trust chip,
detail info rows, bottom sheet mobile and right drawer desktop, instant
search with real count, reset and empty state, reduced motion, focus return.
Adjust: accent darkened #D9531E to #C2410C because white text on the
original is 4.03:1, below 4.5:1. Copy button restored to the card, Gemini
v2 dropped it. Formal Anda copy changed to casual kamu. Header count and
trust chips bound to real data only.
Discard: risk badges, warning banner, hazard tokens (owner correction).
Most copied sort without real counts. A key input field on the public
page, which an earlier draft suggested: never, key entry happens on the secure
page the agent provides. A manual host verify gate before copy activates:
friction theater, the mechanism belongs inside the reviewed prompt.
