§4 · Media: img, picture, video, audio — Concept-by-concept detailed explanation
Source: 02-html-semantics.md — §4 (concepts HTML.04.01–`HTML.04.08`, bullets at lines 1074–1081). Each concept covers: detailed explanation, why we use it, where we use it, why this syntax / what happens if not used, current & future technology fit, mistakes found in the shared file, the correct definition/sentence, and a current HTML example.

Mistakes first — what was wrong in the shared file's §4
No conceptual errors found in HTML.04.04 (picture) or HTML.04.06 (video attributes). The other six bullets are substantively correct but have wording/completeness issues:
Line	Concept	Issue	Correction
1074	HTML.04.01	"""Replaces the image for non-visual users"" overstates what alt does; ""never 'image of'"" is strong guidance, not a formal WCAG rule"	"alt is the image's text alternative; avoid ""image of""/""photo of"" because assistive tech already announces the image role"
1075	HTML.04.02	CSS advice omits height: auto	Use max-width: 100%; height: auto; — without height: auto, the height attribute/presentational hint can keep a fixed height and distort the image when the width shrinks
1076	HTML.04.03	"Lists ""modern formats"" as a srcset apply item"	"srcset selects size/resolution candidates; format switching needs <picture><source type=""…""> or server/CDN content negotiation"
1078	HTML.04.05	"""Lazy hero delays LCP by a full viewport"" is not a measurement"	"Lazy-loading the hero defers/down-prioritizes the LCP image fetch, delaying LCP; the lazy-load threshold is engine-defined, not ""a full viewport"""
1080	HTML.04.07	"""Required for deaf users and SEO"""	Captions/transcripts are required for accessibility (WCAG 1.2.x); SEO is an indirect benefit because the text can be indexed
1081	HTML.04.08	"""alt="""" + aria-hidden"" suggests both are needed"	"alt="""" alone makes an <img> presentational; aria-hidden is for decorative SVG/icon wrappers and must not be used on focusable elements"
1. HTML.04.01 — alt text purpose [P0]
Detailed explanation
alt is the text alternative for an <img>. It becomes the image's accessible name for screen readers, voice control, reader modes, text-only browsers, AI/vision agents, and search engines. It is not a caption, not a tooltip, and not a description bolted on afterward — it is the image's meaning in text.

The value depends on the image's function, not its pixels:
Image role	What alt must express	Example
Informative	The information the image conveys	"alt=""Revenue rose 18% in Q4 2026, led by the EU region"""
Functional (inside a link/button)	The action or destination	"alt=""Search"", alt=""Northwind home"""
Decorative	Nothing — empty string	"alt="""""
Complex (chart/diagram)	Short summary + long description elsewhere	"alt=""Sales pipeline by stage, Q4 2026"" + aria-describedby/`figcaption`"
Logo	Brand name	"alt=""Northwind"""
Avatar	Person's name if meaningful; otherwise decorative	"alt=""Dr. Maya Chen"""
Image of text	The text content; preferably replace with real text	"alt=""Opening hours: 9am–5pm"""
Mechanism and naming rules
- alt is the image's accessible name. For <img>, the name-computation order is aria-labelledby > aria-label > alt > title.
- alt="" makes the image presentational: it is still rendered, but removed from the accessibility tree.
- A missing alt is not the same as empty alt. Browsers/AT may fall back to the filename/URL, title, or announce only "image" — inconsistently. Validators flag it.
- aria-label/`aria-labelledby` override alt; use them for SVG/ARIA widgets, not as a replacement for <img alt>.
- title is a tooltip, not a reliable name; it is not persistent and is unreliable on touch/keyboard.
- figcaption is a visible caption for everyone. It does not replace the text alternative, and duplicating it in alt causes double reading.
- Complex images need two levels: a concise alt plus a long description (figcaption, adjacent text, or aria-describedby). longdesc is obsolete.
- alt is plain text only — no markup. alt on <source> is not a thing; the <img> carries the alternative.
Why we use it
- Information equivalence — blind users must receive the same information (WCAG 1.1.1 Non-text Content, A).
- Voice control — targets elements by accessible name; a filename is unusable, a good alt is a voice target.
- Text-only situations — images blocked, slow networks, email clients, reader modes, print.
- AI agents/automation — browser agents and summarizers read the accessibility tree; alt is the image's machine-readable meaning.
- Search — image search and page understanding use alt as context; this is a supporting benefit, not the primary reason.
- Legal — WCAG 2.2 AA, EAA (June 2025), ADA Title II (WCAG 2.1 AA).
Where we use it
Every content image: product photos, hero images, logos, icons inside links/buttons, charts, diagrams, screenshots, avatars, illustrations, QR codes, infographics. Decorative textures/patterns get alt="". Image maps and <area> need their own alt. CSS background images cannot have alt — use an <img> when the image carries information.

Why this syntax / if not used
Alternative	Why it is not the right tool
title	Tooltip only; not persistent; unreliable on touch/keyboard; not a reliable name
aria-label/`aria-labelledby`	Override alt; appropriate for SVG/ARIA widgets, not a replacement for <img alt>
figcaption	A visible caption, not a text alternative; duplicating it in alt causes double reading
"role=""presentation""/`role=""none""`"	"Hides the image from AT, but alt="""" is the canonical, validator-friendly way for <img>"
Missing alt	Invalid/unpredictable — filename announcements or silence
"alt=""image of …"""	"Redundant — screen readers already announce ""image""/""graphic"""
If omitted or misused:
- Missing alt on 30 images → screen readers announce "IMG_2043.jpg, graphic", "DSC_0112.JPG" — nothing is communicated and navigation becomes noise. Axe/Lighthouse image-alt failure; WCAG 1.1.1 failure.
- alt="" on an informative image → information silently disappears: chart data, product details, error-state illustration.
- alt="" on the only content of a link → the link has no accessible name → screen reader says "link"; voice control cannot click it; WCAG 2.4.4 and 4.1.2 failures.
- Filename as alt → announced literally; no meaning; poor voice-control target.
- Keyword-stuffed alt → spammy, harms UX, can be treated as manipulation; does not meaningfully improve rankings.
- "image of / photo of" → redundant "image, image of a team…" announcements.
- Alt duplicating adjacent text/figcaption → double reading; axe image-redundant-alt.
- Very long alt (a paragraph) → some screen readers read it all in one burst; users cannot skip it easily. Keep alt short; the long description goes elsewhere.
- Wrong/decorative alt on a functional icon → button announced as "image" instead of its action.
- alt on <source> → ignored — the <img> carries the alternative.
- Informative image as CSS background → invisible to AT, reader mode, high-contrast mode, print — information loss.
- **SVG without <title>/`role="img"** → no name or raw path noise; decorative SVG must be aria-hidden="true" focusable="false"`.
- Alt not localized → mixed-language announcements for translated pages.
- Dynamic chart with static alt → stale description that contradicts the visible data.
- Image of text without real text → WCAG 1.4.5 Images of Text (AA) may fail; alt alone does not replace selectable text.
Modern & future tech fit
- Screen readers, voice control, reader modes, and AI/vision agents all consume alt; as AI summarizers and browser automation grow, correct alt becomes more important.
- AI can draft alt text, but a human must review it for accuracy, tone, and context (WCAG still requires a correct alternative).
- Design systems should make alt a required prop on image components, with an explicit decorative option that emits alt="".
- Image CDNs can store alt text as metadata; structured data (ImageObject) supplements but never replaces alt.
- SVG: <title> + role="img" (or aria-label); decorative SVG aria-hidden="true" focusable="false".
Mistakes found in the shared file
- Line 1074: "replaces the image for non-visual users" overstates — alt is a text alternative, not a replacement for the image.
- Line 1074: "never 'image of'" is strong guidance, not a formal WCAG rule. The formal requirement is a correct text alternative; "image of" is simply redundant because the role is already announced.
Correct definition / sentence
Alt text is the alt attribute's text alternative for an <img>: it describes the image's purpose or content for people and machines that cannot see it, is empty (alt="") when the image is purely decorative, and is never a filename, a keyword list, or "image of…".

Example (current HTML)
<!-- Informative -->
<img src="/charts/revenue-2026.avif" width="960" height="540"
     alt="Bar chart: revenue rose 18% in Q4 2026, led by the EU region.">

<!-- Functional image inside a link -->
<a href="/"><img src="/logo.svg" width="120" height="32" alt="Northwind home"></a>

<!-- Decorative: empty alt, attribute still present -->
<img src="/textures/grain.avif" width="400" height="400" alt="" loading="lazy">

<!-- Complex image: short alt + long description -->
<figure>
  <img src="/charts/pipeline.png" width="1200" height="700"
       alt="Sales pipeline by stage for Q4 2026." aria-describedby="pipeline-data">
  <figcaption id="pipeline-data">Leads 1,200 → Qualified 480 → Won 96.</figcaption>
</figure>

<!-- Decorative inline SVG -->
<svg aria-hidden="true" focusable="false" width="24" height="24">…</svg>
<!-- Bad -->
<img src="/IMG_2043.jpg">                        <!-- filename announced -->
<img src="/logo.png" alt="image of logo">          <!-- redundant -->
<a href="/"><img src="/logo.png" alt=""></a>       <!-- link has no name -->
<img src="/charts/sales.png" alt="">               <!-- data lost -->
Verify: DevTools → Accessibility pane (name = alt, role = image, or ignored when alt=""); axe (image-alt, image-redundant-alt); voice-control test by name.
2. HTML.04.02 — width and height attributes [P0]
Detailed explanation
width and height on <img> declare the image's intrinsic dimensions in CSS pixels (valid non-negative integers). Before the file downloads, the browser uses them to:
1. Reserve a layout box of the correct size.
2. Compute the intrinsic aspect ratio, so the box stays proportional when CSS resizes the image.
The attributes are presentational hints: they map to CSS width/`height` and can be overridden by CSS. The standard responsive rule is:
img {
  max-width: 100%;
  height: auto;   /* essential: preserves the attribute ratio */
}
CSS controls the rendered size; the attributes supply the intrinsic size/ratio used before and during load. Both dimensions are needed for the ratio; one dimension alone cannot reserve a correctly shaped box. With srcset, the attributes describe the aspect ratio (and the src fallback); candidates should share that ratio.

Why we use it
- Prevents CLS (Cumulative Layout Shift), a Core Web Vital: text below the image does not jump when the image loads.
- Keeps scroll position, reading position, and tap targets stable.
- Lets the browser lay out the page before images arrive (faster perceived load, fewer mis-taps).
- No JavaScript required; works in every browser and in no-CSS/early-render situations.
Where we use it
Every content <img>: heroes, product grids, cards, thumbnails, avatars, logos, illustrations, screenshots, charts. Also <video> and <iframe> where a fixed aspect ratio matters. Use CSS aspect-ratio on containers for embeds and non-replaced elements.

Why this syntax / if not used
- HTML attributes = intrinsic size; CSS = rendered size. CSS-only width: 100% cannot reserve space before load because the browser does not yet know the ratio.
- Modern complements: CSS aspect-ratio on containers/iframes, content-visibility: auto + contain-intrinsic-size for below-fold sections — but attributes remain the simplest, zero-JS CLS fix for <img>.
- The values must match the real ratio. Wrong values reserve a wrong-shaped box, then the image reflows or distorts.
- width/`height` attributes do not prevent CSS from resizing the image; they only provide the intrinsic ratio and initial size.
- Missing height: auto is a real bug: max-width: 100% shrinks the width, but the height presentational hint stays fixed → distorted image.
- If omitted: every image load shifts content. The shared file's "content jumps 0.3" is a CLS of 0.3 — "poor" (good ≤ 0.1; needs improvement 0.1–0.25; poor > 0.25). Lighthouse flags "Image elements do not have explicit width and height"; the Performance panel shows layout-shift regions.
- Wrong dimensions → distorted box while loading, then a second shift.
- Only CSS width (no attributes) → still shifts, because the ratio is unknown until download.
- Only width attribute, no CSS height: auto → the height hint can force a fixed, distorted height in responsive layouts.
- On slow connections the shift is larger and more visible; ads/embeds without dimensions cause the same problem.
Modern & future tech fit
- CLS remains a Core Web Vital; width/`height` + aspect-ratio is still the standard fix.
- Framework image components (Next.js <Image>, Nuxt <NuxtImg>, Astro) require or emit dimensions.
- content-visibility: auto can skip offscreen rendering for performance, but it is not a substitute for reserved dimensions; pair with contain-intrinsic-size where appropriate.
- AI agents/reader modes and automated visual testing benefit from stable layout (fewer false diffs).
Mistakes found in the shared file
- Line 1075: the CSS advice is incomplete — it says "plus CSS max-width: 100%" but omits height: auto. Without it, the height attribute/presentational hint can keep a fixed height and distort the image when the width shrinks.
Correct definition / sentence
Width and height attributes declare an image's intrinsic dimensions in CSS pixels so the browser can reserve the correct box and aspect ratio before download; CSS then scales the rendered size, normally with max-width: 100%; height: auto;.

Example (current HTML)
<img src="/hero.avif" width="1600" height="900" alt="Northwind studio"
     loading="eager" fetchpriority="high">
img {
  max-width: 100%;
  height: auto;   /* essential: preserves the attribute ratio */
}
/* Alternative/complement for containers and embeds */
.media { aspect-ratio: 16 / 9; }
<!-- Bad: no dimensions; CSS width alone does not reserve the ratio -->
<img src="/hero.avif" style="width:100%">
Verify: DevTools → Rendering → Layout Shift Regions; Performance panel CLS; Lighthouse "Image elements have explicit width and height"; resize the viewport and watch for jumps.
3. HTML.04.03 — srcset and sizes [P0]
Detailed explanation
srcset gives the browser multiple image candidates and lets it download the smallest file that is good enough for the current viewport and pixel density.
Two descriptor systems
- DPR/density descriptors (x) — for images rendered at a fixed CSS size:<img src="/logo.png" srcset="/logo.png 1x, /logo@2x.png 2x"
       width="120" height="32" alt="Northwind">
- Width descriptors (w) + sizes — for images whose rendered width changes by breakpoint:<img
    src="/hero-960.avif"
    srcset="/hero-480.avif 480w,
            /hero-960.avif 960w,
            /hero-1600.avif 1600w"
    sizes="(min-width: 900px) 50vw, 100vw"
    width="1600" height="900"
    alt="Team collaborating in the Northwind studio">
Selection mechanism
The browser reads sizes to estimate the rendered CSS width, multiplies by the device pixel ratio, then typically picks the smallest candidate that covers the requirement. Engines may adjust for network conditions, save-data, or DPR heuristics. src is the fallback for browsers that do not understand srcset; currentSrc reports the chosen URL.
Rules
- Do not mix x and w descriptors in one srcset — all candidates must use the same descriptor type.
- sizes is required with w descriptors; if omitted, it defaults to 100vw, which often makes the browser pick a file that is too large.
- sizes must reflect the actual CSS layout; a mismatch picks the wrong candidate (too big = wasted bytes; too small = blurry).
- srcset is a hint, not a guarantee — browsers may override for network conditions, save-data, or DPR.
- Keep all candidates at the same aspect ratio, or the reserved box (from width/`height`) will be wrong for some candidates.
- Format switching is not a srcset feature — use <picture><source type="…"> or CDN negotiation. Listing AVIF URLs in srcset without type can serve a format the browser cannot decode.
- Do not include candidates larger than the source (upscaling); optimize/compress each candidate.
Why we use it
- Right bytes for the viewport — a 2400px hero on a 360px phone is wasted bandwidth, decode time, and memory.
- Faster LCP and less mobile data; fewer dropped sessions on slow networks.
- Sharper images on high-DPR screens without shipping 2×–3× bytes to everyone.
- No JavaScript; the browser does the selection.
Where we use it
Heroes, content images, product galleries, cards, CMS-driven images, logos/avatars with 1x/`2x`, and any image whose rendered width changes with the layout. Frameworks/CDNs generate candidates; always verify the emitted sizes.

Why this syntax / if not used
- x descriptors when the CSS size is fixed; w + sizes when the rendered width varies. Do not mix them.
- srcset alone chooses resolution; <picture> chooses which source (crop/format).
- If omitted/misused:
  - One huge image for everyone → slow load, high data usage, longer LCP; the shared file's 2400px hero on a 360px phone.
  - One small image for everyone → blurry on retina/large screens.
  - w without sizes → browser assumes 100vw and downloads an unnecessarily large candidate.
  - Wrong sizes → wrong candidate; wasted bytes or visible blur.
  - Mismatched aspect ratios → layout shift or letterboxing despite width/`height`.
  - No src fallback → no image in older browsers/email clients.
  - srcset used for format switching → an unsupported format can fail to render (no type negotiation).
  - Framework/CDN-generated srcset with wrong sizes is a common regression — always inspect currentSrc.
Modern & future tech fit
- AVIF/WebP candidates and CDN resizing are standard; fetchpriority + preload with imagesrcset/`imagesizes` complete the LCP toolkit.
- sizes="auto" is emerging (newer Chromium; verify support in your target browsers) and lets the browser use the rendered size for lazy-loaded images — keep explicit sizes as the reliable baseline.
- Frameworks/CDNs (Next.js Image, NuxtImg, Astro, Cloudinary, imgix) generate candidates; still verify the emitted sizes.
- Client Hints (DPR, Width, Save-Data) and server negotiation can complement srcset; they do not replace it.
Mistakes found in the shared file
- Line 1076: lists "modern formats" as a srcset apply item. srcset selects size/resolution candidates; format selection belongs to <picture><source type="…"> or server/CDN content negotiation. Putting format URLs in srcset without type can serve an undecodable format.
Correct definition / sentence
srcset provides multiple image candidates with density (x) or width (w) descriptors so the browser can download the smallest adequate file; sizes tells the browser the image's rendered CSS width when w descriptors are used, and src remains the fallback.

Example (current HTML)
<!-- Responsive width: w descriptors + accurate sizes -->
<img
  src="/hero-960.avif"
  srcset="/hero-480.avif 480w,
          /hero-960.avif 960w,
          /hero-1600.avif 1600w"
  sizes="(min-width: 900px) 50vw, 100vw"
  width="1600" height="900"
  alt="Team collaborating in the Northwind studio"
  fetchpriority="high">

<!-- Fixed-size image: x descriptors -->
<img src="/logo.png" srcset="/logo.png 1x, /logo@2x.png 2x"
     width="120" height="32" alt="Northwind">
<!-- Bad: w descriptors without sizes; mixed descriptors -->
<img srcset="/hero-480.avif 480w, /hero-1600.avif 1600w">
Verify: DevTools Network → currentSrc and transferred size at different viewport widths/DPR; Lighthouse "Properly size images"; throttled mobile test.
4. HTML.04.04 — picture and art direction [P1]
Detailed explanation
<picture> is a wrapper that lets the browser choose among <source> candidates for:
- Art direction — a different crop/composition per breakpoint (wide banner on desktop, portrait crop on mobile).
- Format fallback — AVIF → WebP → JPEG for browsers with different codec support.
- Media-feature art direction — e.g. light/dark artwork with prefers-color-scheme.
Structure:
<picture>
  <source media="(min-width: 900px)" srcset="/hero-wide.avif" type="image/avif">
  <source media="(min-width: 900px)" srcset="/hero-wide.jpg"  type="image/jpeg">
  <source srcset="/hero-narrow.avif" type="image/avif">
  <img src="/hero-narrow.jpg" width="800" height="1000"
       alt="Northwind studio at dusk" fetchpriority="high">
</picture>
Rules
- <img> is required and must be the last child — it is the fallback and carries alt, width, height, loading, fetchpriority, CSS.
- The browser uses the first matching <source> (media and/or type) and otherwise falls back to <img>.
- <source> supports media, type, srcset, sizes; in <picture> it requires srcset.
- <picture> itself is not rendered/styled — style the <img>.
- Source order matters: modern formats first, fallbacks after; the first match wins.
- alt on <source> is ignored — it belongs on <img>.
Why we use it
- Different crops per breakpoint: a wide banner center-cropped on mobile can cut off faces; art direction swaps to a portrait crop instead (the shared file's exact failure).
- Modern format delivery with automatic fallback: browsers that support AVIF get AVIF; others get WebP/JPEG — no JS.
- Saves bytes and improves LCP for supported browsers without breaking older ones.
- Also useful for prefers-color-scheme art direction (light/dark artwork).
Where we use it
Hero banners, marketing cards, product images with art direction, logos with format fallback, dark/light artwork, avatars with different crops, and any image whose composition (not just resolution) changes by viewport or media feature.

Why this syntax / if not used
- picture is for choosing a source (crop or format); srcset/`sizes` alone is for resolution switching of the same image. Use picture only when the composition or format changes.
- Without type, a <source> may serve a format the browser cannot decode → broken image. Always declare MIME types correctly.
- If misused:
  - Wide banner center-cropped on mobile → the subject's face is cut off.
  - No format fallback → browsers download large JPEGs unnecessarily, or get a format they cannot decode (broken image) if type is missing/wrong.
  - Missing <img> → invalid markup, no fallback, no alt, no dimensions, no priority hints.
  - Wrong source order → the fallback wins over the modern format, or an unsupported format is chosen.
  - alt placed on <source> → the image has no accessible name.
  - <picture> used only for resolution → unnecessary complexity; srcset/`sizes` is simpler.
  - width/`height` omitted on the inner <img> → CLS returns.
  - Art-direction candidates with mismatched aspect ratios and no dimensions → layout shift.
Modern & future tech fit
- AVIF/WebP are broadly supported; JPEG XL support is uneven — only use it behind a <source type> with a fallback.
- CDNs can negotiate formats via Accept headers, making format <picture> optional — but art direction still needs <picture>/`media`.
- Frameworks/CDNs generate <picture> for art direction; verify the inner <img> keeps alt, dimensions, and priority.
- <source media="(prefers-color-scheme: …)"> is a modern, JS-free art-direction tool.
Mistakes found in the shared file
- None — line 1077 is accurate: "picture with source media/type and an img fallback." The only omitted detail is that the <img> must be present and last.
Correct definition / sentence
<picture> is a source-selection wrapper: the browser uses the first <source> whose media and type match, and otherwise falls back to the required inner <img>, which carries the alt, dimensions, and loading hints.

Example (current HTML)
<!-- Art direction + format fallback -->
<picture>
  <source media="(min-width: 900px)" srcset="/hero-wide.avif" type="image/avif">
  <source media="(min-width: 900px)" srcset="/hero-wide.webp" type="image/webp">
  <source media="(min-width: 900px)" srcset="/hero-wide.jpg"  type="image/jpeg">
  <source srcset="/hero-narrow.avif" type="image/avif">
  <source srcset="/hero-narrow.webp" type="image/webp">
  <img src="/hero-narrow.jpg" width="800" height="1000"
       alt="Northwind studio at dusk" fetchpriority="high">
</picture>

<!-- Dark/light art direction -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="/hero-dark.avif">
  <img src="/hero-light.avif" width="1600" height="900" alt="Northwind studio">
</picture>
<!-- Bad: no img fallback; alt on source; no type -->
<picture>
  <source srcset="/hero.avif" alt="Hero">
</picture>
Verify: resize across breakpoints and check Network → currentSrc; block AVIF/WebP to confirm fallbacks; check the a11y tree has the <img> name/role.
5. HTML.04.05 — loading and fetchpriority [P0]
Detailed explanation
Two performance hints on <img> (and related resources):
- loading="eager" | "lazy" — when the browser may fetch:
  - eager (default): fetch as soon as discovered.
  - lazy: defer until the image is near the viewport. The threshold is engine-defined; it is larger on slow connections.
- fetchpriority="high" | "low" | "auto" — relative network priority:
  - high for the LCP/hero image.
  - low for offscreen/background images.
  - auto (default) lets the browser decide.
- Complement: decoding="async" to avoid blocking the main thread while decoding (a hint).
- For late-discovered LCP images (CSS background, JS-rendered), use <link rel="preload" as="image" imagesrcset="…" imagesizes="…">.
Best practice: hero/LCP = loading="eager" fetchpriority="high"; below the fold = loading="lazy"; never lazy-load the LCP image.

Why we use it
- Controls the LCP race: the hero downloads early at high priority; offscreen images do not compete for bandwidth.
- Faster first paint and LCP; less wasted data; better experience on slow networks.
- Native, declarative — no JS, works with framework image components and CDNs.
Where we use it
Hero/LCP images, above-the-fold product images, below-fold galleries, long articles, infinite scroll, iframes, and CSS-background heroes (via preload). fetchpriority is also available on <link rel="preload"> and <script>.

Why this syntax / if not used
- loading="lazy" on the hero defers/down-prioritizes the LCP fetch — the classic anti-pattern.
- fetchpriority="high" is a hint, not a guarantee; browsers can override for network conditions/save-data.
- Do not mark many images high — they compete and the hint loses meaning.
- preload can cause double downloads if its href/`imagesrcset` does not match what the <img> selects; match imagesrcset/`imagesizes` exactly.
- Preload only genuinely late-discovered LCP resources; normal <img> discovery is already early.
- loading is supported on <img> and <iframe> — not on CSS background images (those are discovered by the CSS parser and can be preloaded).
- Combining loading="lazy" with fetchpriority="high" is contradictory for the LCP image.
- If omitted/misused:
  - Lazy hero → the LCP image is fetched late/low priority → delayed LCP.
  - Every image at default priority → the hero competes with dozens of below-fold images; LCP worsens on slow connections.
  - No preload for a CSS/JS-discovered hero → late discovery, late LCP.
  - Over-preloading / mismatched preload → duplicated downloads, wasted bandwidth, potentially slower LCP.
  - Lazy-loading above-the-fold images → blank areas on first paint; carousels may show empty slides.
  - Lazy images in print/reader modes or hidden containers may never load when needed.
  - Lighthouse flags lazy-loaded LCP images; the Performance panel shows the LCP breakdown.
Modern & future tech fit
- LCP is a Core Web Vital (good ≤ 2.5 s; needs improvement 2.5–4 s; poor > 4 s).
- fetchpriority is supported in current browsers and used by frameworks/CDNs; also available on <link rel="preload"> and <script>.
- Native lazy loading is widely supported; sizes="auto" is emerging for lazy images.
- Newer patterns: Speculation Rules for navigations, content-visibility: auto for below-fold sections, Early Hints/HTTP 103 for server-assisted preloading (server-dependent).
- AI agents do not care about priority, but users and Core Web Vitals do; performance remains a UX/ranking signal.
Mistakes found in the shared file
- Line 1078: "lazy hero delays LCP by a full viewport" is imprecise. Lazy-loading the hero defers/down-prioritizes the LCP image fetch, delaying LCP; the lazy threshold is engine-defined and varies with connection speed, so "a full viewport" is not a measurement.
Correct definition / sentence
loading tells the browser whether to fetch an image immediately (eager) or defer it until near the viewport (lazy); fetchpriority is a relative network-priority hint (high/`low`/`auto`), and the LCP image should be eager + high, never lazy.

Example (current HTML)
<!-- LCP hero: eager + high -->
<img src="/hero-1600.avif"
     srcset="/hero-800.avif 800w, /hero-1600.avif 1600w"
     sizes="100vw" width="1600" height="900"
     alt="Northwind studio"
     loading="eager" fetchpriority="high" decoding="async">

<!-- Below the fold: lazy -->
<img src="/gallery-1.avif" width="800" height="600" alt="…" loading="lazy">

<!-- Late-discovered LCP image (e.g., CSS background hero) -->
<link rel="preload" as="image"
      href="/hero-1600.avif"
      imagesrcset="/hero-800.avif 800w, /hero-1600.avif 1600w"
      imagesizes="100vw"
      fetchpriority="high">
<!-- Bad: lazy on the hero -->
<img src="/hero.avif" loading="lazy" alt="Hero">
Verify: Lighthouse LCP breakdown and lazy-LCP audit; Performance panel LCP marker; Network priority column; throttled mobile test.
6. HTML.04.06 — Video attributes [P1]
Detailed explanation
Native <video> attributes that control playback and accessibility:
Attribute	Meaning	Notes
controls	Native play/pause/volume/fullscreen UI	Omit only for fully custom, keyboard-accessible controls
autoplay	Start automatically	Reliable only when muted in most browsers
muted	Start with no sound	Required for reliable autoplay; avoids WCAG 1.4.2 issues
playsinline	Play inline on iOS instead of forcing fullscreen	Essential for background/inline video on iPhone
loop	Repeat	Common for ambient/background video
"preload=""metadata"" | ""none"" | ""auto"""	How much to fetch up front	The default is auto (browser decides); metadata is a good balance; none for click-to-play
poster	Image shown before playback	Prevents a black/blank box
width / height	Reserve space (CLS)	Use intrinsic ratio
<source src type>	Format fallbacks	e.g. WebM/MP4/AV1
<track>	Captions/subtitles/descriptions	See concept 7
fallback text inside <video>	Shown by browsers without video support	Keep it meaningful
Also relevant: disablepictureinpicture, disableremoteplayback, crossorigin (for cross-origin text tracks), aria-label/`title` for the video's accessible name, and respecting prefers-reduced-motion.

Why we use it
- Cross-browser playback correctness — especially iOS playsinline and muted autoplay policies.
- Reliable autoplay for background/ambient video (muted).
- No black box — poster gives an immediate visual.
- No wasted bytes — preload="metadata" avoids downloading the whole file up front.
- Accessibility — captions/descriptions and user controls.
- Layout stability — width/height reserve space.
Where we use it
Hero/background video, product demos, testimonials, course lessons, marketing clips, social embeds, and audio-only content via <audio>. Background video should be muted, looping, decorative, and reduced-motion aware; instructional video should have controls, captions, and a transcript.

Why this syntax / if not used
- Without muted, audible autoplay is blocked in most browsers → static poster/black box.
- Without playsinline, iOS Safari may open fullscreen on play, breaking inline layouts.
- Without poster, users see blank/black until the first frame (some browsers paint the first frame; do not rely on it).
- Without <track kind="captions">, deaf users get no captions; without a transcript, audio-only content is inaccessible.
- preload="auto" on many videos wastes bandwidth; metadata balances.
- Omitting controls without building keyboard-accessible custom controls makes the video unusable for keyboard/AT users.
- Autoplaying motion can trigger vestibular issues — respect prefers-reduced-motion and provide pause (WCAG 2.2.2 Pause, Stop, Hide, A; 1.4.2 Audio Control, A for audio > 3 s).
- If misused:
  - Autoplay blocked + black box — no muted, so the browser blocks playback, and without poster the area is black/blank.
  - iOS fullscreen takeover — no playsinline.
  - Blank/black video area — no poster.
  - Huge bandwidth use — preload="auto" on hero/background videos.
  - No captions — deaf/HoH users get silent video (WCAG 1.2.2 failure).
  - No transcript — audio-only content has no text alternative (WCAG 1.2.1 failure).
  - Inaccessible custom controls — no keyboard, no focus styles, no ARIA → WCAG 2.1.1/4.1.2 failures.
  - Motion sickness/distraction — autoplay without pause/reduced-motion; WCAG 2.2.2 failure.
  - Layout shift — no width/height on the video.
  - Unsupported format — no <source type> fallback → broken playback.
Modern & future tech fit
- Native video remains the baseline; AV1/VP9/HEVC with <source type> fallbacks.
- Streaming: HLS/DASH via MSE or native HLS (Safari); <video> stays the presentation layer.
- Media Session API (navigator.mediaSession.metadata) integrates OS media controls; Picture-in-Picture API (video.requestPictureInPicture(), disablePictureInPicture) where supported.
- Autoplay policies and prefers-reduced-motion are stable; expect stricter autoplay/battery policies over time.
- AI transcription pipelines consume captions/transcripts; WCAG 1.2.x keeps captions mandatory.
Mistakes found in the shared file
- None — line 1079 is accurate: muted playsinline loop preload="metadata", captions track, poster image. Optional nuance: preload is a hint, not a guarantee; browsers may fetch more or less.
Correct definition / sentence
Video attributes control how a native <video> loads and plays — controls for user control, muted + autoplay for policy-compliant autoplay, playsinline for iOS, poster for the pre-play frame, preload for bytes, and <track> for captions/descriptions.

Example (current HTML)
<video
  autoplay muted loop playsinline
  preload="metadata"
  poster="/video/hero-poster.avif"
  width="1280" height="720"
  aria-label="Northwind studio walkthrough">
  <source src="/video/hero.webm" type="video/webm">
  <source src="/video/hero.mp4" type="video/mp4">
  <track kind="captions" src="/video/hero.en.vtt" srclang="en" label="English" default>
  Your browser does not support the video element.
</video>
@media (prefers-reduced-motion: reduce) {
  /* Pause/hide decorative autoplay video via JS on load */
}
<!-- Bad: audible autoplay, no poster, no captions -->
<video src="/hero.mp4" autoplay loop></video>
Verify: test in Chrome/Safari/Firefox and iOS Safari; check autoplay, inline playback, poster, captions menu, keyboard controls, reduced-motion behavior.
7. HTML.04.07 — Captions and transcripts [P1]
Detailed explanation
- Captions — synchronized text for deaf/hard-of-hearing users, including speaker identification and meaningful non-speech sounds ([applause], [door closes]). Delivered with:<track kind="captions" src="/video/demo.en.vtt" srclang="en" label="English" default>
  WebVTT is the native format (.vtt, served as text/vtt).
- Subtitles — kind="subtitles"; translation of dialogue for users who can hear but do not understand the language. Not the same as captions.
- Audio descriptions — kind="descriptions"; narrated visual information for blind/low-vision users.
- Chapters — kind="chapters" for navigation; metadata — kind="metadata" for scripted cues.
- Transcript — a full text version of the media, linked near it; essential for audio-only content and a fallback when captions fail.
Track rules:
- kind defaults to subtitles if omitted; use captions for deaf/HoH.
- srclang is required for kind="subtitles"; it is good practice for captions too.
- label is the user-facing name in the track menu.
- default marks the initial track; use it on at most one track per media element.
- Multiple tracks/languages are allowed.
- Cross-origin tracks require CORS (crossorigin on <video> and proper Access-Control-Allow-Origin).
Why we use it
- Deaf/HoH users get the audio content; blind users get visual descriptions.
- Works in noisy/quiet environments, language learning, search, and AI summarization.
- WCAG: 1.2.1 Audio-only/Video-only (A), 1.2.2 Captions (Prerecorded) (A), 1.2.3 Audio Description or Media Alternative (A), 1.2.4 Captions (Live) (AA), 1.2.5 Audio Description (Prerecorded) (AA), 1.4.2 Audio Control (A).
- SEO is indirect: search engines can index transcript/caption text; captions are not a direct ranking factor.
- Legal/compliance: WCAG 2.2 AA, EAA (June 2025), ADA Title II.
Where we use it
Marketing video, product demos, course lessons, webinars, interviews, social clips, podcasts/audio articles, live streams, and any video with speech or meaningful sound. Audio-only content always needs a transcript link.

Why this syntax / if not used
- <track> is native and needs no JS; kind="captions" is the correct type for deaf/HoH (subtitles are for translation).
- srclang/`label`/`default` make tracks selectable and correctly labeled.
- WebVTT supports cue timing, voice spans (<v Speaker>), sound annotations, positioning, and styling — more capable than plain SRT for web use.
- Burned-in/open captions are visible but not selectable, translatable, or screen-reader-readable as text, and cannot be turned off; they can satisfy the visual caption need but lose the text-alternative/search benefits.
- A transcript covers audio-only content and is a fallback when captions fail; captions alone do not help podcasts.
- Auto-generated captions must be reviewed — errors can change meaning.
- If omitted/misused:
  - Deaf users get silent video (the shared file's exact failure for audio-only content).
  - Audio-only content with no text alternative — podcasts, audio articles, voice messages are inaccessible (WCAG 1.2.1).
  - Search engines and AI tools cannot index the speech; less discoverable content.
  - Captions without kind/`srclang` → mislabeled tracks, wrong default, poor UI.
  - Cross-origin track blocked → captions silently fail to load (CORS).
  - Auto-captions unreviewed → wrong words, missing speaker IDs, no sound descriptions.
  - Captions only, no transcript → audio-only content still inaccessible; no copyable text.
  - Burned-in captions → not customizable, not translatable, not screen-reader text.
  - Legal/compliance risk: WCAG 1.2.x failures; EAA/ADA exposure.
Modern & future tech fit
- WebVTT + <track> is the native baseline; platforms add caption editors and ML auto-captioning (human review required).
- Transcripts feed search, AI summarizers, and LLM retrieval — increasingly valuable as AI consumes web content.
- HLS/DASH sidecar captions for streaming; live captions (WCAG 1.2.4) via professional services or speech-to-text + review.
- Future codecs/streaming do not change the accessibility requirement.
Mistakes found in the shared file
- Line 1080: "required for deaf users and SEO" — captions/transcripts are required for accessibility (WCAG 1.2.x); SEO is an indirect benefit because the text can be indexed, not a requirement.
Correct definition / sentence
Captions are synchronized text alternatives for the audio track, including speaker identification and meaningful sounds; transcripts are full text versions of the media; both are accessibility requirements, and WebVTT <track kind="captions"> is the native delivery mechanism.

Example (current HTML)
<video controls preload="metadata" width="1280" height="720"
       poster="/video/demo-poster.avif">
  <source src="/video/demo.mp4" type="video/mp4">
  <track kind="captions" src="/video/demo.en.vtt" srclang="en" label="English" default>
  <track kind="captions" src="/video/demo.es.vtt" srclang="es" label="Español">
  <track kind="descriptions" src="/video/demo-desc.en.vtt" srclang="en" label="Audio description">
</video>
<p><a href="/video/demo-transcript.html">Read the full transcript</a></p>

<audio controls preload="metadata" src="/podcast/ep-12.mp3"></audio>
<p><a href="/podcast/ep-12-transcript.html">Transcript — Episode 12</a></p>
WEBVTT

00:00:01.000 --> 00:00:04.000
<v Maya>Welcome to the Northwind studio tour.

00:00:04.500 --> 00:00:06.000
[soft music]
<!-- Bad: no captions, no transcript -->
<video src="/demo.mp4" controls></video>
Verify: turn captions on/off; check the track menu; confirm Network loads .vtt with text/vtt and CORS; test with a screen reader; check the transcript link.
8. HTML.04.08 — Decorative media [P2]
Detailed explanation
Media that carries no information — textures, gradients, background patterns, ambient/looping video, ornamental icons. It should be hidden from assistive tech and kept cheap:
- <img> → alt="" (canonical decorative marker; aria-hidden="true" is redundant but harmless; role="presentation"/`none` also works).
- Inline SVG → aria-hidden="true" focusable="false" and no <title>, or role="img" + <title> if meaningful.
- CSS background-image for pure decoration (no alt possible, not in the accessibility tree).
- Compress hard (AVIF/WebP/SVG); prefer CSS gradients/patterns where possible.
- Decorative video: muted, loop, no controls, no audio, and prefers-reduced-motion respected.
- Do not hide informative media as decoration — if it conveys information, it needs a text alternative.
Why we use it
- Keeps the accessibility tree clean — no "texture.png" announcements.
- Reduces bytes/decoding cost and improves performance.
- Avoids distracting motion and attention theft.
- WCAG 1.1.1 exempts purely decorative content when implemented correctly.
Where we use it
Section backgrounds, gradients, noise/grain textures, dividers, ornamental icons, decorative illustrations, ambient background video, and purely visual hover effects.

Why this syntax / if not used
- Empty alt (not missing alt) is the standard decorative <img> marker; missing alt makes AT guess/filename, empty alt removes it.
- aria-hidden on an <img> with alt="" is redundant; use aria-hidden="true" on wrappers/icon fonts/SVG. Never put aria-hidden on focusable elements.
- CSS backgrounds are fine for decoration but wrong for informative images (no alt, not in reader mode/print/high contrast).
- alt on decorative images inside links must not remove the link's only accessible name.
- Compress decorative assets aggressively — they should cost neither attention nor bytes.
- If misused:
  - A 2MB texture announced by the screen reader — decorative image left with a filename/missing alt → noisy, slow.
  - Screen-reader noise from dozens of ornamental images; users must step through irrelevant graphics.
  - Wasted bandwidth and decode time; slower LCP/INP on low-end devices.
  - Distracting autoplay motion; motion sickness; WCAG 2.2.2 failure.
  - Informative image marked decorative → information loss (charts, diagrams, product details).
  - aria-hidden on a focusable element → focusable but invisible to AT — a severe accessibility bug.
  - CSS background used for informative content → invisible in high-contrast/reader/print modes.
  - Decorative image as the only content of a link → link loses its name.
Modern & future tech fit
- Empty alt/`aria-hidden` are stable across AT and AI agents; CSS backgrounds remain standard for pure decoration.
- AVIF/WebP/SVG keep decorative assets tiny; prefers-reduced-motion should disable decorative autoplay video.
- Decorative SVGs should not carry titles/roles; icon systems should expose a decorative vs meaningful mode.
Mistakes found in the shared file
- Line 1081: "alt="" + aria-hidden" suggests both are required. alt="" alone makes an <img> presentational and removes it from the accessibility tree; aria-hidden is for decorative SVG/icon wrappers and must not be used on focusable elements. Using both on an <img> is redundant but harmless.
Correct definition / sentence
Decorative media conveys no information: mark <img> with alt="", hide decorative inline SVG with aria-hidden="true" focusable="false", use CSS backgrounds for pure decoration, and keep the assets compressed and motion-reduced.

Example (current HTML)
<!-- Decorative image: empty alt alone is enough -->
<img src="/textures/noise.avif" alt="" width="400" height="400" loading="lazy">

<!-- Decorative inline SVG -->
<svg aria-hidden="true" focusable="false" width="24" height="24">…</svg>

<!-- Decorative background via CSS -->
<section class="hero">…</section>
.hero {
  background-image: url("/textures/hero-gradient.avif");
  background-size: cover;
}
<!-- Bad: decorative image announced; informative image hidden -->
<img src="/textures/noise.png">        <!-- missing alt -->
<img src="/charts/sales.png" alt="">   <!-- informative image lost -->
Verify: accessibility tree shows no decorative images; axe image-alt/`image-redundant-alt` pass; Network shows small decorative assets; reduced-motion test stops motion.
Quick decision table — which media tool to use
Situation	Use
Same image, different resolutions	srcset + sizes
Different crop per breakpoint	<picture> + <source media>
Different format with fallback	<picture> + <source type>
Fixed-size logo/avatar	srcset with 1x/`2x`
LCP hero	"loading=""eager"" fetchpriority=""high"" (+ preload if late-discovered)"
Below-the-fold image	"loading=""lazy"""
Decorative image	"alt="""""
Decorative SVG	"aria-hidden=""true"" focusable=""false"""
Informative chart	Short alt + long description
Image-only link	alt describes the destination
Video with speech	"<track kind=""captions""> + transcript"
Audio-only content	Transcript link
Autoplay background video	"muted playsinline loop preload=""metadata"" + poster + reduced-motion handling"
File upload preview	width/`height` + alt describing the image
Current & future technology summary — why §4 is future-proof
Technology / trend	§4 concepts it depends on
Screen readers (NVDA, JAWS, VoiceOver, TalkBack, Narrator)	"alt, alt="""", captions/transcripts, decorative markers, video aria-label"
Voice control (Voice Access, macOS Voice Control)	accessible names from alt; image-only links need a destination name
AI/vision agents and summarizers	alt as machine-readable image meaning; transcripts/captions as text
Core Web Vitals (LCP, CLS)	width/`height`, srcset/`sizes`, loading, fetchpriority, preload
Responsive images	srcset/`sizes`, <picture>, currentSrc, CDN resizing
Modern formats	AVIF/WebP via <picture type> or CDN negotiation; JPEG XL only with fallback
Mobile playback	muted, playsinline, preload, poster, <source type>
Streaming	HLS/DASH + MSE/native HLS; <video> presentation layer
Media Session / Picture-in-Picture	OS media controls, PiP APIs
Accessibility law	WCAG 1.1.1, 1.2.x, 1.4.2, 1.4.5, 2.2.2, 2.4.4, 4.1.2; EAA (June 2025), ADA Title II (WCAG 2.1 AA)
Motion sensitivity	prefers-reduced-motion, pause controls, no unstoppable autoplay
Frameworks/CDNs	Next.js Image, NuxtImg, Astro, Cloudinary, imgix; verify emitted sizes/`alt`/dimensions
Summary — §4 mistake status for all 8 concepts
ID	Concept	Mistake now?	Notes
HTML.04.01	alt text purpose	⚠️ Minor wording	"""replaces the image"" overstates; ""never image of"" is guidance, not a formal rule (line 1074)"
HTML.04.02	width/height attributes	⚠️ Incomplete CSS	Add height: auto alongside max-width: 100% (line 1075)
HTML.04.03	srcset and sizes	⚠️ Format claim	"""Modern formats"" belong to <picture type>/CDN, not srcset (line 1076)"
HTML.04.04	picture and art direction	✅ None	Accurate; <img> must be present and last
HTML.04.05	loading and fetchpriority	⚠️ Imprecise	"Lazy hero defers/down-prioritizes the LCP fetch, not ""a full viewport"" (line 1078)"
HTML.04.06	Video attributes	✅ None	Accurate; preload is a hint
HTML.04.07	Captions and transcripts	⚠️ SEO wording	Accessibility requirement; SEO is indirect (line 1080)
HTML.04.08	Decorative media	⚠️ Redundant/ambiguous	"alt="""" alone; aria-hidden for SVG/wrappers (line 1081)"
Bottom line: §4 is substantively accurate and future-proof — the fixes are wording and completeness, not conceptual errors. Native <img>, <picture>, <video>, <audio>, and <track> remain the foundation; AVIF/WebP, srcset/`sizes`, fetchpriority, preload, aspect-ratio, prefers-reduced-motion, Media Session/PiP, and WebVTT extend them without replacing them.