§1 · Document structure & metadata — Corrected detailed reference
Source: 02-html-semantics.md — §1 (HTML.01.01–`HTML.01.08`)

Scope: full text/html documents and current browser/platform behavior, verified December 2026.

Each concept covers: what it is, why it matters, where and how to use it, failure modes, examples, current-technology nuance, verification, and future-proof notes.

Mental model
A web page is a contract with every consumer that reads it: browsers, screen readers, search crawlers, social previewers, translation tools, installers, reader modes, and AI agents. The eight rules in §1 are the document-level part of that contract.
- Semantic markup describes meaning.
- CSS describes appearance.
- JavaScript describes behavior.
The visible design can change completely; the semantic contract should remain stable. Future-proofing means using durable, standards-based contracts instead of device- or styling-specific tricks.
Quick reference
ID	Rule	Main job	Critical precision
HTML.01.01	Doctype	Select standards mode	Mode is not locked for life; document.open() resets it
HTML.01.02	lang	Declare the document language	"Inherited; XML and HTML rules differ; lang="""" means unknown"
HTML.01.03	Head order	Discover critical resources early	Mostly performance/discovery guidance, with a few real spec constraints
HTML.01.04	Viewport meta	Fit the layout to mobile screens	Defined by CSS Viewport, not HTML core; never block zoom
HTML.01.05	Headings	Express document structure	One h1 is a convention, not a parser cap
HTML.01.06	<title>	Name the document	“No more than one,” not “exactly one” in every case
HTML.01.07	Favicon and manifest	Identity and app metadata	A missing favicon usually gives a default/blank icon, not a guaranteed broken image
HTML.01.08	Comments and hidden content	Separate notes from inactive content	Hidden is not one mechanism; until-found and inert behave differently
1. HTML.01.01 — Doctype [P0]
What it is
<!doctype html> is a DocumentType node (Node.DOCUMENT_TYPE_NODE, document.doctype) — not an element, not a tag that renders, and not a request for a DTD. Browsers do not fetch a DTD for it.

While the parser starts in its initial insertion mode, the doctype selects the rendering mode:
- No-quirks mode — modern standards behavior. Selected by <!doctype html>.
- Quirks mode — legacy compatibility behavior. Selected when the doctype is missing or malformed, or by some legacy doctypes.
- Limited-quirks mode — “almost standards” behavior. Selected by some legacy doctypes, such as XHTML 1.0 Transitional or HTML 4.01 Transitional with a system identifier.
The mode affects CSS parsing and layout, not just visual styling.
Why we use it
One line with zero network cost puts the browser into modern standards behavior and prevents “mystery CSS bugs” that are really quirks-mode behavior.

Quirks mode can change:
- Percentage-height handling.
- Table and form-control sizing.
- Line-height behavior.
- Case-insensitive matching of class and ID selectors.
- Acceptance of unitless lengths and hashless colors.
- Other legacy CSS and layout quirks.
A full-height layout collapsing is not proof of quirks mode: standards-mode pages also collapse when ancestor heights are missing.
Where and how to use it
Put it first in every full text/html document:
<!doctype html>

A conforming legacy-compatible form also exists:
<!DOCTYPE html SYSTEM "about:legacy-compat">

Use it in:
- index.html, SSR/server layouts, framework root templates.
- iframe documents loaded via src.
- HTML-based email templates and print/PDF export shells.
- Error, auth, and maintenance pages.
Do not put a doctype inside fragments, component returns, or <template> content.
What goes wrong
Problem	Result
Missing or malformed doctype	Quirks mode
Some legacy doctypes	Limited-quirks mode
Assuming CSS1Compat means no-quirks only	Limited-quirks is also reported as CSS1Compat
Assuming mode never changes	document.open() resets the document to no-quirks
Current nuance
- The mode is not locked for the document’s lifetime. document.open() resets the document to no-quirks mode.
- iframe srcdoc documents are always no-quirks.
- XML/XHTML documents parsed as XML are always no-quirks.
- document.compatMode returns:
  - "BackCompat" → quirks mode.
  - "CSS1Compat" → no-quirks or limited-quirks.
- Because CSS1Compat does not distinguish no-quirks from limited-quirks, exact checks should inspect document.doctype.
document.compatMode;
document.doctype.name === "html";
document.doctype.publicId === "";
document.doctype.systemId === "" ||
document.doctype.systemId === "about:legacy-compat";

Example and verification
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Pricing — Northwind</title>
  </head>
  <body>…</body>
</html>

Verify in the console:
document.compatMode; // "CSS1Compat" (no-quirks or limited-quirks) or "BackCompat" (quirks)
document.doctype;    // inspect name, publicId, systemId

Future-proof
Quirks mode will remain because browsers must keep old pages working. New CSS and layout features are designed and tested against no-quirks mode.
2. HTML.01.02 — html lang [P0]
What it is
lang is a global attribute holding one BCP 47 language tag. On <html> it declares the page’s default language. On descendants it overrides the language for that subtree.
<html lang="en">

Valid examples: en, en-US, pt-BR, zh-Hans, sr-Latn.
Invalid examples: en_US, English, EN us.
Why we use it
lang drives:
- Screen-reader pronunciation and voice selection.
- Hyphenation and line-breaking rules.
- CJK glyph selection.
- Spellcheck and editing tools.
- Browser translation detection.
- CSS :lang() selectors.
- <q> quotation marks.
- Search and AI language signals.
It is required for WCAG 3.1.1 Language of Page. WCAG 3.1.2 Language of Parts applies to passages in another language.
Where and how to use it
- On <html> of every document: SSR layouts, SPA shells, email HTML, iframes.
- On inline spans or phrases in another language.
- Update document.documentElement.lang on SPA locale changes.
<html lang="en">
  <body>
    <p>Our Paris team says <span lang="fr">bonjour</span>.</p>
  </body>
</html>

// SPA locale switch
document.documentElement.lang = "fr-CA";

Set direction separately:
<html lang="ar" dir="rtl">

lang does not translate the page, does not set text direction, and is not a substitute for dir, Intl locale selection, or hreflang.
What goes wrong
Problem	Result
Missing lang	WCAG 3.1.1 failure; screen readers may guess pronunciation
Wrong lang	Screen readers may use the wrong phoneme set
Stale lang after SPA locale change	Confidently wrong pronunciation
Foreign phrase without lang	Wrong pronunciation and hyphenation
Using xml:lang in text/html	No language-processing effect
Current nuance
- Language is inherited through the flat tree, including from a shadow host.
- lang="" explicitly means “language unknown” and stops inheritance.
- In text/html, a literal xml:lang attribute has no language-processing effect. Use lang.
- In XML/XHTML, xml:lang is the language attribute and takes precedence. Conformance requires a matching lang when both are present.
- If no element supplies a language, the non-conforming <meta http-equiv="content-language"> pragma can set a default. Otherwise higher-level protocol information such as HTTP Content-Language is the final fallback. If none exists, the language is unknown.
- If the resulting tag is not recognized, it is treated as an unknown language with that tag; validators should still flag it.
Example and verification
<html lang="en">
  <body>
    <p>The team said <span lang="fr">“bonjour”</span> before the meeting.</p>
  </body>
</html>

Verify:
- document.documentElement.lang
- Accessibility tree document language
- HTML validator
- Screen reader with language switching
- SPA locale changes update <html lang>
Future-proof
Voice interfaces, translation, search, and AI systems increasingly depend on explicit language metadata. BCP 47 is stable and durable.
3. HTML.01.03 — Head order [P1]
What it is
Head order is the sequence of metadata, preloads, styles, and scripts inside <head>. Browsers parse HTML sequentially and use a speculative preload scanner to discover resources early.

Head order is mostly a performance and discovery contract, not a rigid universal spec order. Real constraints include:
- A normal document head contains one or more metadata content elements, exactly one <title>, and no more than one <base>.
- For iframe srcdoc documents or when title information comes from a higher-level protocol: zero or more metadata content elements, no more than one <title>, and no more than one <base>.
- A character encoding declaration must be completely within the first 1,024 bytes of the document.
Why we use it
The browser cannot render until it has enough CSS. It cannot discover fonts declared inside CSS until that CSS is parsed. A synchronous script can stop parsing and delay discovery of everything after it.

Good order:
- Starts critical CSS and font fetches earlier.
- Reduces invisible text and font-swap layout shift.
- Avoids parser-blocking surprises.
- Prevents duplicate fetches.
- Makes the first viewport usable sooner.
Recommended order
1. <meta charset="utf-8"> — within the first 1,024 bytes.
2. <base href> if used — before any URL-bearing element; no more than one <base>.
3. <meta name="viewport"> — early, so mobile layout starts correctly.
4. <title> — tab, bookmark, screen reader, search.
5. Description, canonical, robots, Open Graph/Twitter — server-rendered for consumers that do not run JavaScript.
6. preconnect / dns-prefetch — only for origins used early.
7. preload — critical font (as="font", type, crossorigin) and critical LCP image (as="image", fetchpriority="high").
8. Critical inline <style> + <link rel="stylesheet"> — CSS is render-blocking; avoid @import for critical CSS.
9. <script src defer> / <script type="module"> — early discovery without parser blocking. Inline scripts in <head> are allowed, but keep them minimal; a tiny theme bootstrap is the common render-critical exception. A CSP delivered via <meta http-equiv="Content-Security-Policy"> applies only to content after it, and some directives are ignored in meta form.
10. Favicon, manifest, theme-color, JSON-LD — identity/polish, not render-critical.
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Pricing — Northwind</title>
  <meta name="description" content="Simple plans for teams of every size.">
  <link rel="canonical" href="https://example.com/pricing">

  <link rel="preconnect" href="https://cdn.example.com" crossorigin>
  <link rel="preload" href="/fonts/inter-var.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/hero.avif" as="image" fetchpriority="high">

  <style>/* small critical CSS */</style>
  <link rel="stylesheet" href="/styles.css">
  <script src="/app.js" defer></script>

  <link rel="icon" href="/favicon.svg" type="image/svg+xml" sizes="any">
  <link rel="manifest" href="/site.webmanifest">
  <meta name="theme-color" content="#0f172a">
</head>

What goes wrong
Problem	Result
Fonts discovered late	Fallback text, then swap and layout shift
Synchronous script early	Parsing stops; later resources are discovered late
CSS @import for critical CSS	Serial fetch chain
Font preload without crossorigin	Duplicate fetch
Charset after 1,024 bytes	Mojibake or re-parsing risk
Too many preloads	Bandwidth competition; critical resources suffer
Assuming manifest loads immediately	"It is fetched lazily; only the first rel=""manifest"" is used"
Current tooling
As checked in December 2026, Lighthouse 13.8.0 uses audits such as render-blocking-insight and viewport-insight. Older audit names such as “Render-blocking resources,” uses-rel-preload, and uses-rel-preconnect may not appear in current default reports.
Verification
- DevTools → Network, cache disabled, mobile throttling.
- Check waterfall: charset, CSS, fonts, critical scripts start early.
- Confirm fonts are not fetched twice.
- Confirm <meta charset> is within the first 1,024 bytes.
- Test with JavaScript disabled to inspect the initial HTML.
Future-proof
Streaming HTML, 103 Early Hints, speculation rules, and evolving Core Web Vitals all reward early discovery. Make critical resources discoverable early; do not make the browser wait for non-critical work.
4. HTML.01.04 — Viewport meta [P0]
What it is
<meta name="viewport"> configures the mobile layout viewport — the width CSS lays out against. Its behavior is defined by the CSS Viewport Module Level 1, not by WHATWG HTML core.
<meta name="viewport" content="width=device-width, initial-scale=1">

Two viewports matter:
- Layout viewport — the canvas CSS lays out against (window.innerWidth).
- Visual viewport — the portion currently visible, especially when zoomed (window.visualViewport).
Why we use it
Without a viewport meta tag, mobile browsers commonly use a virtual layout viewport around 980 CSS pixels wide and zoom out. The result is the classic “tiny desktop site”: unreadable text, small tap targets, desktop-like media query widths, and sometimes horizontal scrolling for fixed-width layouts.

With width=device-width, the page lays out at device width, media queries fire at expected sizes, and text and controls become usable.
How to use it
Baseline:
<meta name="viewport" content="width=device-width, initial-scale=1">

- width=device-width is the essential part.
- initial-scale=1 is common but often unnecessary. Add it when content overflow causes unwanted zoom-out.
Do not block zoom:
<!-- Avoid -->
<meta name="viewport" content="width=device-width, maximum-scale=1, user-scalable=no">

Blocking zoom conflicts directly with WCAG 1.4.4 Resize Text. WCAG 1.4.10 Reflow requires content to reflow at a 320 CSS-pixel-equivalent width, so responsive CSS is still required. iOS 10+ generally ignores zoom-blocking settings, but do not rely on that.

For edge-to-edge layouts:
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">

.hero {
  padding-top: env(safe-area-inset-top);
  padding-right: env(safe-area-inset-right);
  padding-bottom: env(safe-area-inset-bottom);
  padding-left: env(safe-area-inset-left);
}

viewport-fit is defined in CSS Round Display Level 1.

Optional virtual-keyboard behavior:
<meta name="viewport" content="width=device-width, interactive-widget=resizes-content">

Values:
- resizes-visual — default; visual viewport resizes, layout does not.
- resizes-content — both resize; content reflows.
- overlays-content — neither resizes; keyboard overlays content.
What goes wrong
Problem	Result
Missing viewport meta	Mobile renders zoomed out on a wide virtual viewport
Fixed width such as width=1024	Horizontal scrolling
viewport-fit=cover without safe-area padding	Content under notches
maximum-scale=1 / user-scalable=no	Blocks zoom; harms low-vision users; conflicts with WCAG 1.4.4
Using viewport meta instead of responsive CSS	Fails WCAG 1.4.10 reflow goal
Current nuance
- Desktop browsers generally ignore the tag during normal desktop browsing; mobile emulation and some embedded contexts may apply it.
- A viewport meta in <body> or inserted late by JavaScript may still apply in some browsers — local Chrome 159 testing showed this — but it is non-conforming and can cause reflow and layout shift.
- Keep one viewport tag early in <head>.
- Use 100dvh / 100svh / 100lvh instead of 100vh for full-height mobile layouts.
- Use at least 16px input font size to avoid iOS focus-zoom rather than blocking zoom.
Verification
- Device mode at several widths, including 320px.
- window.innerWidth and window.visualViewport.
- Confirm media queries fire at expected breakpoints.
- Test 200% text zoom and 400% page zoom.
- Lighthouse viewport-insight.
- axe meta-viewport.
- Real-device test for notched devices if using viewport-fit=cover.
Future-proof
Foldables, virtual keyboards, changing browser toolbars, notches, and dynamic viewport units make responsive CSS, safe-area insets, and dynamic units more durable than device-specific hacks.
5. HTML.01.05 — One h1 and heading structure [P0]
What it is
<h1> through <h6> are heading elements. They represent levels of document structure, not font sizes.
<h1>Pricing</h1>
<h2>Plans</h2>
<h3>Starter</h3>

Why we use it
- Screen-reader users navigate by heading lists and next-heading shortcuts.
- Reader modes use headings to build tables of contents.
- Search engines use headings to understand topic structure.
- AI summarizers and agents use headings to segment content.
- Relevant WCAG criteria: 1.3.1 Info and Relationships, 2.4.6 Headings and Labels, and 2.4.10 Section Headings.
How to use it
<main id="main">
  <h1>Pricing</h1>

  <section aria-labelledby="plans-heading">
    <h2 id="plans-heading">Plans</h2>
    <h3>Starter</h3>
    <h3>Team</h3>
  </section>
</main>

Guidelines:
- Use one page-level <h1> by convention.
- Reusable cards, modals, and navigation chrome should not emit <h1>. Pass a heading level or use a styled non-heading element.
- Avoid skipped levels.
- Style headings with CSS, not by choosing a level for its size.
- A named <section> should use aria-labelledby pointing at its heading.
- A clip-based visually hidden heading still counts if it remains in the accessibility tree.
- display: none removes a heading from the accessibility tree.
- <h1> does not automatically name <main>.
- In an SPA, update the <h1> per route and move focus to it or <main>.
- role="heading" with aria-level can create a custom heading, but native headings are preferable.
What goes wrong
Problem	Result
Reused cards emitting multiple <h1> elements	Heading-list noise
Skipped levels (h1 → h4)	Weak or misleading outline
No <h1>	Heading navigation lacks a clear starting point
<div> styled bold	No heading structure
Choosing h4 because it looks right	Structure follows styling instead of meaning
Current nuance
- The HTML specification does not cap <h1> at one. However, MDN notes that multiple <h1> elements are allowed only when not nested in the old nested-sectioning pattern, which is now non-conforming. One <h1> remains a practical accessibility convention, not a parser rule.
- The old sectioning outline algorithm — where <section> nesting would generate heading levels automatically — was never implemented by browsers or screen readers. Do not rely on it.
- The current outline is a flat list of all headings in document tree order. If a document has headings, at least one heading should be level 1, and each following heading must be no more than one level deeper than the previous heading. A page starting at h2 is conforming but discouraged.
- New headingoffset and headingreset attributes adjust computed heading levels:
  - headingoffset takes a valid integer from 0 to 8.
  - headingreset is boolean and stops ancestor offset traversal.
  - Computed levels cap at 9.
  - Traversal crosses shadow roots through the host.
- As of December 2026 compatibility data: Chrome 151 behind a flag, Firefox 162, Safari 27.3. Support is new and limited. These are explicit computed-level adjustments, not a return of automatic section headings.
Verification
- Accessibility tree heading list.
- Screen-reader heading navigation.
- axe page-has-heading-one and heading-order.
- Component tests in multiple page contexts, not only a demo page.
Future-proof
Web components and shadow DOM need careful heading-level coordination. Reader modes, search, and AI systems benefit from explicit hierarchy.
6. HTML.01.06 — <title> element [P1]
What it is
<title> names the document. In HTML it is text-only: the parser treats its content as RCDATA, so tags are literal text and character references decode. It is exposed as document.title.
<title>Pricing — Northwind</title>

Why we use it
The title appears in:
- Browser tabs.
- Bookmarks and history.
- Search-result title links.
- Social and link previews.
- Screen readers as the initial page announcement.
It is required for WCAG 2.4.2 Page Titled.
How to use it
- Pattern: Primary thing — Product.
- Make it unique per route.
- Make it descriptive out of context.
- Front-load the unique part.
- Localize per locale.
- Around 50–60 characters is a practical heuristic, not a hard limit.
- Server-render a useful initial title.
- Update document.title on SPA route changes.
- Pair title changes with focus management or a route announcement; title changes alone are not reliably announced.
<title>Pricing — Northwind</title>

// SPA route update
document.title = `${pageTitle} — Northwind`;

What goes wrong
- Generic titles make tabs, bookmarks, and history indistinguishable.
- Missing title fails WCAG 2.4.2.
- Search and social previews lack a useful name.
- Non-rendering crawlers, many social unfurlers, and the initial HTML response see no title.
- A title set only by client-side JavaScript may be rendered by Googlebot, but server rendering is more reliable, and first paint may show a blank or placeholder title.
Current nuance
- The spec says there must be no more than one <title> per document.
- Normal HTML documents require exactly one in <head>.
- Zero is allowed for iframe srcdoc documents or when title information comes from a higher-level protocol.
- document.title uses the first title element, strips leading and trailing ASCII whitespace, and collapses internal runs of ASCII whitespace to a single space.
- Google truncates title links by device width and may rewrite them based on page content.
- The <title> is not the <h1>, and it is not the <iframe> element’s title attribute.
Verification
- Browser tab and bookmark name.
- document.title.
- Lighthouse document-title in SEO and accessibility.
- Search preview and social preview.
- SPA route changes update the title.
Future-proof
Tabs, previews, AI summaries, and link unfurlers all need a stable document name. Server-rendered, descriptive titles are more durable than client-only changes.
7. HTML.01.07 — Favicon and manifest [P2]
What it is
A favicon is the small icon shown in tabs, bookmarks, history, search results, and home screens. A web app manifest is a JSON file describing an installable app: name, icons, start URL, display mode, and colors.
How to use it
<link rel="icon" href="/favicon.svg" type="image/svg+xml" sizes="any">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="/favicon.ico" sizes="16x16 32x32 48x48">
<link rel="apple-touch-icon" href="/apple-touch-icon.png" sizes="180x180">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#0f172a">

Manifest:
{
  "name": "Northwind",
  "short_name": "Northwind",
  "start_url": "/",
  "display": "standalone",
  "background_color": "#ffffff",
  "theme_color": "#0f172a",
  "icons": [
    { "src": "/icon-192.png", "sizes": "192x192", "type": "image/png" },
    { "src": "/icon-512.png", "sizes": "512x512", "type": "image/png" },
    { "src": "/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable" }
  ]
}

Place icon and manifest links after critical resources in <head>; they are not render-critical.
Icon selection
Browsers consider type, media, and sizes:
- If several icons are equally appropriate, the last declared is used.
- If an icon is unsupported or unsuitable, the browser tries the next appropriate icon.
- sizes="any" marks a scalable icon such as SVG.
- A browser may automatically request /favicon.ico if no icon is declared.
Google Search favicons
Google Search’s documented favicon formats are:
- BMP
- GIF
- ICO
- PNG
- JPEG
- PPM
- TIFF
SVG is not in that list. Google asks for a square icon, at least 8×8, recommends larger than 48×48, and prefers a stable URL.

SVG favicon support in browsers:
- Chrome 80+
- Firefox 41+
- Safari/iOS 26.0+
Older Safari needs PNG or ICO. Provide a raster fallback for Google Search and older software.
Manifest details
- Fields: name, short_name, start_url, display, background_color, theme_color, icons.
- Icons should include 192×192 and 512×512 sizes, plus a maskable 512 icon with important content inside the centered safe zone.
- Newer members include id, scope, shortcuts, screenshots, display_override, and monochrome icons.
- Relative URLs resolve against the manifest’s own URL.
- Cross-origin manifests need CORS.
- Only the first rel="manifest" is used.
- The manifest is fetched lazily when needed, such as during install.
- Favicons are aggressively cached; renaming the file is a practical cache-bust.
- apple-touch-icon is commonly 180×180 PNG for iOS home screens. iOS does not reliably use manifest icons.
- theme-color can have light/dark media variants.
Chrome install criteria
Current web.dev guidance includes:
- HTTPS.
- A manifest with name or short_name.
- 192px and 512px icons.
- start_url.
- display set to fullscreen, standalone, minimal-ui, or window-controls-overlay.
- prefer_related_applications absent or false.
- Engagement heuristics such as at least one click or tap and 30 seconds of viewing.
Current web.dev criteria do not require a service worker. Other browsers have similar but not identical rules.
What goes wrong
- A missing favicon usually gives a generic globe/blank icon or a /favicon.ico request/404. A broken/fallback icon appears when a linked icon fails; it is not guaranteed merely because no icon was declared.
- A missing manifest prevents standards-based installability metadata and Chrome install promotion. It does not guarantee that every home-screen shortcut is impossible; manual shortcuts and apple-touch-icon may still work.
- SVG-only favicons may not satisfy Google Search or older Safari.
- Assuming a manifest alone guarantees installation ignores browser criteria.
Current tooling and verification
- DevTools → Application → Manifest.
- Confirm the manifest loads without errors.
- Confirm all icons load at expected sizes.
- Check the browser tab and bookmark icon.
- Test “Add to Home Screen” on iOS and Android.
- Check Google Search favicon guidelines and recrawl behavior.
- As checked in December 2026, Lighthouse 13.8.0’s default config has no PWA or installability audits.
Future-proof
Installable web apps, adaptive icons, maskable icons, foldables, and app launchers depend on icon and manifest metadata. Use SVG + PNG/ICO fallbacks + maskable + apple-touch-icon.
8. HTML.01.08 — Comments and hidden content [P1]
Comments
HTML comments (<!-- … -->) are real DOM Comment nodes (nodeType === 8) that ship in the response. They are visible in View Source, the network tab, scrapers, and AI agents.

Rules:
- Comments are never private and never a security boundary.
- Keep only build-time, license, or deliberate developer notes.
- Strip static commented-out markup in production; version control is the archive.
- Do not strip runtime hydration comment markers on SSR output. React streaming/Suspense uses markers such as <!--$?-->, <!--$-->, and <!--/$-->. Vue fragment anchors also use comment markers for hydration.
Processing instructions
HTML now defines real processing instructions, distinct from comments:
<?target data?>
<?target data>

Rules:
- The target may contain ASCII alphanumerics, -, and _.
- It must start with an ASCII letter or _.
- It must not be xml or xml-stylesheet, case-insensitively.
- The data must not contain > and must not end with ?.
In text/html, <?xml ...?> and <?xml-stylesheet ...?> are bogus comments, not processing instructions. Processing instructions mark a location for further processing; they do not run code.

Experimental <template for> is not broadly supported. Current compatibility data lists Chrome 150, with Firefox and Safari absent. Do not build production behavior on it yet.
Hidden content is not one mechanism
Mechanism	Rendering and layout	Accessibility and interaction	Use for
hidden	Usually display: none; author CSS can override	Removed from accessibility tree; not focusable	Content not currently relevant
"hidden=""until-found"""	Subtree content not rendered; element box may still generate, participate in layout, and paint its own margin, border, padding, and background; needs layout containment	Subtree hidden until revealed; find-in-page and fragment navigation can reveal it; beforematch → remove hidden → scroll	Collapsible content that must stay findable
inert	Visible; layout preserved	Removed from accessibility tree; not focusable, clickable, selectable, or editable; find-in-page excluded where supported	Off-canvas menus, background UI
<template>	Not rendered	Inert; not in accessibility tree	Markup cloned later
display: none	Not rendered; no layout	Removed from accessibility tree; not focusable or searchable	Truly removed content
visibility: hidden	Not painted; space kept	Removed from accessibility tree; not focusable	Invisible spacing
"aria-hidden=""true"""	Still visible	Removed from accessibility tree; focusable unless also removed	Decorative, non-focusable content only
opacity: 0 / off-screen	Still rendered	Still in accessibility tree and focusable	Visual effects only; never hiding
hidden details
- hidden is a presentation hint, not a security control.
- Author CSS can override it, for example with display: block.
- Hidden sections are still active in some respects: scripts and form controls inside may still execute or submit. Use inert or disabled when interaction must be removed.
hidden="until-found" details
- Typically implemented with content-visibility: hidden.
- The element’s subtree is not rendered, but the element box may still generate, participate in layout, and paint its own margin, border, padding, and background.
- It needs layout containment to be revealable.
- If computed display is none, contents, or inline, find-in-page and fragment navigation will not reveal it.
- On reveal, the browser fires beforematch, removes the hidden attribute, and scrolls to the element.
- Support is uneven: Chrome 102+, Firefox 148+ with partial support from 139, Safari 26.2 partial with scroll issues.
inert details
- Keeps visual layout but removes hit-testing, focus, selection and editing, accessibility-tree exposure, and find-in-page matching where supported.
- Has no built-in visual cue, so style inactive regions clearly.
- A modal <dialog> opened with showModal() escapes an ancestor’s inertness unless inert is set directly on the dialog.
- Find-in-page exclusion is supported in Chrome 124+ and Firefox 120+, but not in Safari according to current compatibility data.
- CSS interactivity is experimental; current compatibility data lists Chrome 135 only.
<template> and aria-hidden
- <template> content is not part of the active document, is not rendered, is not in the accessibility tree, does not run scripts, and is cloned when needed.
- template.content is a DocumentFragment; document.querySelectorAll does not see inside it. Use template.content.querySelector(...).
- aria-hidden="true" removes content from the accessibility tree but does not hide it visually and does not remove focusability.
- Never put aria-hidden="true" on a focusable element or an ancestor of focusable elements.
What goes wrong
Problem	Result
Secrets or stale copy in comments	Leaked to every client
CSS-only closed menus using opacity: 0 or off-screen positioning	Remain focusable and appear in screen-reader lists
aria-hidden on focusable links	“Focus on nothing” experience
hidden used as security	Data exposed in source/DOM
display: none content expected to be findable	Browser Find cannot reach it
inert without visual cue	Active-looking controls appear unresponsive
Stripping all SSR comments	Breaks hydration markers
Example
<!-- Build-time note: strip comments in production. Never put secrets here. -->

<template id="row-template">
  <tr><td></td><td></td></tr>
</template>

<div hidden>Not shown until revealed</div>
<div hidden="until-found">Findable collapsible content</div>
<div inert>Visible but not focusable or announced</div>

<span aria-hidden="true">Decorative icon</span>

Verification
- View source and network response for leaked comments.
- Accessibility tree for hidden and inert content.
- Tab order for focusability.
- Browser Find for hidden="until-found".
- beforematch behavior if relied on.
- inert behavior in target browsers, including find-in-page.
- Modal dialogs and focus return.
- Confirm aria-hidden is never on focusable content.
Future-proof
Browsers and assistive technology are moving toward semantic hidden state, not pixel tricks. inert, hidden="until-found", and content-visibility connect hiding with interaction, findability, and rendering performance. AI agents and reader modes benefit when “hidden” means something explicit.
Complete modern example
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Pricing — Northwind</title>
    <meta name="description" content="Simple plans for teams of every size.">

    <link rel="preconnect" href="https://cdn.example.com" crossorigin>
    <link rel="preload" href="/fonts/inter-var.woff2" as="font" type="font/woff2" crossorigin>
    <link rel="stylesheet" href="/styles.css">
    <script src="/app.js" defer></script>

    <link rel="icon" href="/favicon.svg" type="image/svg+xml" sizes="any">
    <link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
    <link rel="apple-touch-icon" href="/apple-touch-icon.png" sizes="180x180">
    <link rel="manifest" href="/site.webmanifest">
    <meta name="theme-color" content="#0f172a">
  </head>
  <body>
    <main id="main">
      <h1>Pricing</h1>

      <section aria-labelledby="plans-heading">
        <h2 id="plans-heading">Plans</h2>
        <h3>Starter</h3>
        <h3>Team</h3>
      </section>

      <template id="plan-row">
        <div class="row">…</div>
      </template>

      <div hidden>Not currently shown</div>
      <div hidden="until-found">Collapsed content that browser Find can reveal</div>
      <nav inert>Off-canvas navigation</nav>
    </main>
  </body>
</html>

Verification checklist
- [ ] <!doctype html> is the first line of every full HTML document.
- [ ] <html lang> uses a valid BCP 47 tag and updates on locale changes.
- [ ] <meta charset> is within the first 1,024 bytes.
- [ ] The viewport meta uses width=device-width; zoom is not blocked.
- [ ] There is one clear page-level <h1> by convention, with no skipped levels.
- [ ] <title> is unique, descriptive, server-rendered, and updated on SPA routes.
- [ ] Favicons include SVG plus PNG/ICO fallbacks and apple-touch-icon.
- [ ] The manifest includes name/`short_name`, start_url, display, 192px and 512px icons, and a maskable icon.
- [ ] Comments are stripped from production, except framework hydration markers.
- [ ] Hidden content uses the right mechanism: hidden, hidden="until-found", inert, <template>, or aria-hidden for decorative content.
- [ ] Keyboard, screen reader, 320px width, 200% text zoom, and 400% page zoom are tested.
- [ ] Verification uses current Lighthouse and browser compatibility data, not stale audit names.
Primary sources
- WHATWG HTML Living Standard — https://html.spec.whatwg.org/multipage/
- CSS Viewport Module Level 1 — https://drafts.csswg.org/css-viewport/
- CSS Round Display Level 1 — https://drafts.csswg.org/css-round-display/
- W3C Web App Manifest — https://www.w3.org/TR/appmanifest/
- WCAG 3.1.1 Language of Page — https://www.w3.org/WAI/WCAG22/Understanding/language-of-page.html
- WCAG 1.4.4 Resize Text — https://www.w3.org/WAI/WCAG22/Understanding/resize-text.html
- WCAG 1.4.10 Reflow — https://www.w3.org/WAI/WCAG22/Understanding/reflow.html
- WCAG 2.4.2 Page Titled — https://www.w3.org/WAI/WCAG22/Understanding/page-titled.html
- Google Search favicon guidance — https://developers.google.com/search/docs/appearance/favicon-in-search
- Google Search title link guidance — https://developers.google.com/search/docs/appearance/title-link
- web.dev install criteria — https://web.dev/articles/install-criteria
- MDN Browser Compat Data — https://github.com/mdn/browser-compat-data