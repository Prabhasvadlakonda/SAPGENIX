# WEB.04 · Rendering pipeline: DOM → CSSOM → layout → paint → composite — expanded explanations


---

# WEB.04.01 · Parse HTML → DOM — expanded explanation

## At a glance

The HTML parser turns response bytes into the **DOM tree**, incrementally, token by token. The
biggest interruption in that process is a classic parser-blocking script. Three things:

1. A plain `<script src>` in `<head>` **halts parsing** until it downloads and executes.
2. `defer` downloads in parallel, executes after parsing, in order; `async` executes on arrival.
3. Pending stylesheets also block script *execution*, since the script may read computed styles.

---

## 1. What it is: parsing under interruption

The parser builds DOM nodes as bytes arrive, so a script halfway down can touch what exists so
far — which is why it must pause for a parser-blocking script: that script may read or rewrite
the DOM around it. While paused, a **preload scanner** speculatively fetches subresources it can
see in the bytes, so discovery does not wait — but execution and tree-building still pause.

| Script form | Download | Executes | Order |
|---|---|---|---|
| `<script src>` (plain) | Parser paused | After download | Document order |
| `async` | Parallel | As soon as ready | None |
| `defer` | Parallel | After parse, before `DOMContentLoaded` | Document order |
| `type="module"` | Parallel (+ imports) | Deferred by default | Dependency order |

---

## 2. Applying it

- **Non-critical JS goes `defer`/`module` or to the end of `<body>`;** the canonical sync script
  in `<head>` delays everything after it, first paint included, by download-plus-execute time.
- **Keep parser-blocking scripts minimal:** a few lines that must run before body renders (theme
  class, flags). Inline scripts block too — a large inline bootstrap is a blocking script.
- **`async` only for order-independent code** (analytics); shared state needs `defer` or modules.
- Diagnostics: Performance panel shows the parser idle gap; Coverage shows how much parser-
  blocking JS was used before first paint at all.

---

## 3. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Blank page until a bundle downloads (canonical) | Sync script in `<head>` halts parse | `defer`/module, end of body, tiny bootstrap only |
| Script runs before its dependency | `async` on ordered code | `defer` or ES modules with imports |
| “Element not found” script errors | Ran before its DOM existed | `defer`, end of body, or `DOMContentLoaded` |

---

## 4. Do / Don't

**Do:** default external scripts to `defer`/modules; audit `<head>` scripts by bytes and time.
**Don't:** ship framework bundles as sync `<script src>` in `<head>`; use `async` where order matters.

---

## Sources

- WHATWG HTML Standard — parsing and script execution models
- MDN — *defer*, *async*, script loading strategies

---


# WEB.04.02 · CSSOM construction — expanded explanation

## At a glance

The CSSOM is the parsed, matched, cascaded style tree built from every applicable stylesheet.
**The browser will not paint while stylesheets ahead of the content are still building CSSOM** —
CSS is render-blocking by definition. Three things:

1. CSS is parsed, selectors matched to DOM elements, cascade applied → computed style per element.
2. A pending `<head>` stylesheet holds first paint — and holds following scripts, which may read styles.
3. Selector cost recurs at every later style recalculation, not only at load.

---

## 1. What it is: three steps, one block

**Parse.** Stylesheets tokenize into rules as bytes arrive. An `@import` chain is serial — each
import waits for the previous sheet; never build a critical path on `@import`.

**Match + cascade.** Matching runs right-to-left: the rightmost key selector picks candidates,
ancestor parts filter them. `*`, `[attr=…]`, and deep descendant chains therefore cost more
candidates on a large DOM — keep selectors shallow and class-keyed. Survivors are ordered by
origin, specificity, and source order.

**Compute.** Inheritance and initial values fill the rest: the computed style per element, input
to the render tree (Part G). Any DOM/style mutation re-dirties affected elements; the next frame
pays a **style recalculation** over the dirty set, widened by broad selectors.

---

## 2. Applying it

- **Inline critical CSS only** — the few KB the above-fold render needs, inside the HTML — and
  **defer the rest** (preload-and-swap patterns, or CSS loaded with its view), with a `<noscript>`
  fallback. The canonical 400 KB blocking sheet is parse + match + cascade before one pixel.
- **Keep selectors shallow and class-keyed**, scoped to the smallest stable subtree; this pays at
  first render and at every recalculation for the page’s life.
- Measure with Coverage (unused CSS per route) and Performance “Recalculate Style” entries;
  unused-at-load CSS is a defer candidate today and a recalc risk tomorrow.

---

## 3. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| 400 KB CSS before any pixel (canonical) | Whole design system in one blocking sheet | Critical inline, rest deferred/route-split |
| Style recalculation dominates scrolling | Broad selectors over a large DOM | Shallow class-keyed selectors, narrow state classes |
| Waterfall of CSS fetches before paint | `@import` chains | Parallel `<link>` sheets, bundled |

---

## 4. Do / Don't

**Do:** inline critical above-fold CSS, defer the rest; keep selectors shallow and class-keyed.
**Don't:** put the whole stylesheet in `<head>` “because it caches”; build critical CSS on `@import`.

---

## Sources

- MDN — *CSSOM*, *Critical rendering path*, *Specificity*
- web.dev — *Eliminate render-blocking resources*

---


# WEB.04.03 · Render-blocking resources — expanded explanation

## At a glance

A render-blocking resource must finish **before first paint**: mainly `<head>` stylesheets and
parser-blocking scripts before the content (Parts A–B). This is the most common controllable
cause of slow **LCP**, because the hero element cannot paint until the blockers ahead clear.
Three things:

1. CSS blocks paint until its CSSOM exists; early sync JS blocks the DOM in front of it.
2. A font *stylesheet* blocks like any CSS; the font *file* is governed by `font-display`.
3. The LCP image usually does not block render — it is *discovered* late, behind the blockers.

---

## 1. What blocks, and what only looks like it does

| Resource | Blocks paint? | Mechanism |
|---|---|---|
| `<link rel=stylesheet>` in `<head>` | **Yes** | CSSOM incomplete → render tree cannot build (Part B) |
| Sync `<script src>` before content | **Yes** | Parser halt (+ possible CSS wait, Part A) |
| Font CSS file | **Yes, as CSS** | Same stylesheet rule |
| Font file (woff2) | Not directly | `font-display: swap` paints fallback, then swaps |
| Hero `<img>` | No | Paints when *discovered*, decoded, unblocked — often late |

That last row is the practical LCP story: the hero is frequently network-ready long before the
CSS/JS ahead of it finish, so it paints late for reasons unrelated to the image itself.

---

## 2. Applying it: audit, then unblock in order

**Audit with evidence:** Lighthouse “Eliminate render-blocking resources,” Coverage (unused
CSS/JS before first paint), Performance waterfall. The canonical three font CSS files plus two
JS bundles before the hero shows up there immediately.

- **CSS:** inline critical, defer rest (Part B); one self-hosted font sheet; no `@import` chains.
- **JS:** `defer`/modules for everything except a tiny pre-paint bootstrap (Part A).
- **Fonts:** `font-display: swap`/`optional`, preload the one critical woff2, size-adjust fallback.
- **Hero asset:** `fetchpriority="high"` and/or `preload as="image"` (web-section Part G,
  `WEB.01.07`) so discovery is not the bottleneck once blockers are gone.

In traces, find the gap between HTML arrival and first paint, read blockers off the waterfall in
that gap, fix largest first, and re-measure LCP per class — blockers are additive.

---

## 3. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Slow LCP, fast server and images | Hero waits behind CSS/JS blockers | Inline critical CSS, defer JS, early hero hint |
| Three font CSS + two bundles before hero (canonical) | Accreted `<head>`, never audited | One font sheet + preloaded woff2; deferred bundles |
| Text invisible, then pops in (FOIT) | Blocking `font-display` behaviour | `swap`/`optional`, preloaded font, adjusted fallback |

---

## 4. Do / Don't

**Do:** audit blockers per route with Coverage/Lighthouse; budget `<head>` additions like bytes.
**Don't:** treat “cached after first visit” as a fix for first-visit LCP; add head resources unchecked.

---

## Sources

- web.dev — *LCP*, *Eliminate render-blocking resources*, *Font performance*
- MDN — *`font-display`*, *`fetchpriority`*

---


# WEB.04.04 · Layout/reflow — expanded explanation

## At a glance

Layout computes the **geometry** of every box — position and size — from DOM and computed styles.
It is synchronous, main-thread, and normally runs once per frame when dirty. The danger is
forcing it **mid-script**: reading geometry after a write makes the browser run a full layout
immediately to answer. Three things:

1. Geometry-affecting writes (size, position, font, display, flex/grid inputs) dirty layout.
2. Geometry reads on a dirty tree force an immediate layout — a **forced reflow**.
3. Cost scales with tree size; mid-range phones pay first. Batching reads-then-writes is the fix.

---

## 1. What it is: dirty flags and forced answers

Writing anything geometry-relevant sets the dirty flag; otherwise the next frame reuses cached
boxes — which is why one animation step is cheap and a read/write loop is not. The browser
cannot answer “how tall is it now?” from stale boxes, so it recomputes on the spot, in the
middle of your loop, once per turn.

| Operation | Effect |
|---|---|
| Write `width`/`height`/`margin`/`top`/`font-size`/`display` | Style recalc + layout dirty |
| Read `offset*`, `client*`, `scroll*`, `getBoundingClientRect()` | If dirty: **forced synchronous layout** |
| Read `getComputedStyle()` (layout props) | Forced recalc, sometimes layout |
| Read cached rects / transform-only values | No new layout forced |

---

## 2. Applying it

- **Batch: read all, compute, then write all** (pattern in Part H); cache measurements and
  invalidate on resize (`ResizeObserver`) or content change.
- **Prefer non-layout motion:** `transform`/`opacity` (Part I) move pixels without geometry.
- **Shrink the solved tree:** `content-visibility: auto` off-screen, virtualized lists, and
  `contain` so a local change does not reflow the page.
- **Let the browser name it:** Performance “Forced reflow” entries and console layout warnings
  point at the offending read directly.

---

## 3. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Frame drops in a measure-and-move loop (canonical) | Read geometry → write style → repeat | Batch reads/writes; cache rects; transform |
| Resize handler melts the main thread | Layout read per resize event | `ResizeObserver` cache + rAF-flagged handler |
| One widget change reflows the whole page | No containment, large dirty subtree | `contain: layout` on independent subtrees |

---

## 4. Do / Don't

**Do:** batch reads then writes, cache geometry, animate transforms for movement.
**Don't:** interleave `offsetHeight`/`getBoundingClientRect` reads with writes in loops or handlers.

---

## Sources

- MDN — *Layout*, forced synchronous layout, `getBoundingClientRect`
- web.dev — *Rendering performance*

---


# WEB.04.05 · Paint — expanded explanation

## At a glance

Paint turns laid-out boxes into pixels: backgrounds, borders, text, images, gradients, and
shadows are recorded as display items and rasterized into layer tiles. Cost scales with **area ×
per-pixel complexity** — a small shadow change is free, a full-viewport blurred gradient
repainting on scroll is not. Three things:

1. Any visual change invalidates a region; that region is repainted in full.
2. Blur, large shadows, and big gradients cost per pixel, over every pixel they cover.
3. Unless content sits in its own composited layer (Part F), paint is main/raster-path work.

---

## 1. What it is: invalidation and rasterization

A style/content change computes the **invalidation region** — the smallest rectangle covering
what changed — and re-records/re-rasterizes those display items into tiles. Effects multiply the
bill: `box-shadow` and `filter: blur()` are convolved over their full footprint, so a 60 px blur
on a large element paints a large, soft, expensive rectangle on *every* invalidation. Scrolling
repaints only content not already in a composited layer; otherwise the compositor moves tiles.

A non-promoted, animated, full-screen gradient is the worst combination: large area, costly
fill, repainted continuously.

---

## 2. Applying it

- **Limit paint area:** small contained elements repaint cheaply; prefer animating a small layer
  (Part F) over repainting a big surface.
- **Promote only what animates;** static content should not carry permanent layers (Part F).
- **Bound effects:** shrink shadow/blur area, pre-render static effects into images, keep live
  blur for small regions.
- **Diagnose by stage:** separate Recalculate Style / Layout / Paint costs in traces — the fix
  for a paint-bound frame is wasted on a layout-bound one (Part D). Paint Flashing (green
  invalidation regions) shows the cost rectangle directly.

---

## 3. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Full-viewport blurred gradient repaints on scroll (canonical) | Large costly fill, continuously invalidated | Shrink/pre-render gradient; composite the moving layer |
| Hovering a card drops frames | `box-shadow`/background animated on a large card | Transform/opacity motion; static shadow |
| Scroll jank only over hero sections | Big non-composited areas re-rasterized | Promote scroll containers deliberately; bound layers |

---

## 4. Do / Don't

**Do:** keep animated surfaces small, pre-render expensive static effects, use Paint Flashing.
**Don't:** animate giant shadows/blurs/gradients viewport-wide; layer-promote everything “just in case”.

---

## Sources

- MDN — *Paint*, compositing and rendering performance
- web.dev — *Rendering performance* (stage costs)

---


# WEB.04.06 · Compositing — expanded explanation

## At a glance

Compositing splits the page into **layers** — rasterized textures the GPU/compositor thread can
move, scale, and fade without the main thread. That is what makes `transform`/`opacity` cheap
(Part I): the pixels exist, only placement changes. Three things:

1. Each layer is GPU memory, roughly area × device-pixel-ratio² — layers are not free.
2. Promotion triggers: 3D transforms, `will-change`, video/canvas, scroll containers.
3. `will-change` is a promise of imminent animation: add shortly before, **remove after**.

---

## 1. What it is: textures the compositor moves

The compositor holds rastered tiles in stacking order. Animating a layer’s transform/opacity is
a matrix operation at composite time — no style recalc, layout, or paint — and scrolling stays
on the compositor thread while JS is busy. The bill arrives as backed textures (a fullscreen
layer at DPR 3 costs tens of megabytes), up-front rasterization, and eviction hitches under
memory pressure. Promotion therefore trades memory, paid once, for near-free motion after —
worth it for few, continuously animated elements; pure overhead for static content.

---

## 2. Applying it

- **Animate `transform`/`opacity`** on the few moving elements (Part I) — the whole fast path.
- **`will-change: transform` sparingly:** add just before the animation, remove after. Permanently
  on, it pins layers and their memory for the page’s lifetime.
- **Budget layers** in the Layers panel (count, total backing size, reasons); remove blanket
  `translateZ(0)` hacks on sight.
- **Check scrollers:** janky scroll is often a non-composited container repainting (Part E) — or
  too many overlapping layers fighting for memory. Diagnostics: Layers panel + Performance
  Composite/GPU tracks; a correct fix shows exactly one layer appear, then disappear.

---

## 3. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Slower after adding `translateZ(0)` everywhere | Layer explosion (canonical): memory/raster > paint saved | Remove blanket hacks; promote only animated elements |
| `will-change` permanently on all cards | Hint treated as a free switch | Add before animation, remove after; audit layers |
| Smooth desktop, jank on phone | Layer stack exceeds mobile GPU memory | Fewer, smaller layers; reduce animated area |

---

## 4. Do / Don't

**Do:** promote few animated elements, verify in Layers panel, lifecycle-manage `will-change`.
**Don't:** spray `translateZ(0)`/`will-change` as a speed hack; expect compositing to fix JS/layout cost.

---

## Sources

- MDN — *Compositing and rendering performance*, `will-change`
- web.dev — *Compositing*, *Stick to transform and opacity*

---


# WEB.04.07 · Critical rendering path — expanded explanation

## At a glance

The critical rendering path is the dependency chain from first bytes to first paint. Every stage
waits for the previous one, and each render-blocking resource (Part C) delays the final paint.
Four things worth carrying away:

1. Path: **HTML → DOM → CSSOM → render tree → layout → paint → composite**.
2. The render tree is the DOM filtered to visible, styled nodes (`display:none`, `<script>` excluded).
3. Only first-paint needs are critical; everything else can stream in after.
4. TTFB/HTML size start the path (`WEB.01.08`); blockers decide the rest.

---

## 1. What it is: the chain and its gates

```
HTML bytes ─► DOM (Part A) ─┐
CSS bytes  ─► CSSOM (Part B) ─┴─► render tree ─► layout (Part D) ─► paint (Part E) ─► composite (Part F)
```

Each arrow is a hard dependency: no render tree until DOM **and** CSSOM exist for the content in
view; no layout until the tree exists; no paint until boxes exist. The two dominant gates are the
parser-blocking script (Part A, left column) and the head stylesheet (Parts B–C, top column).
Every optimization in §4 is an attack on one arrow of this diagram.

---

## 2. Applying it: critical first, then everything else

1. **HTML fast and lean:** TTFB, small shell, streaming where possible (`WEB.01.08`).
2. **Critical CSS inline** (above-fold only, Part B); other CSS deferred or route-loaded.
3. **No parser-blocking JS before content** (Part A); defer/module the rest.
4. **Hero asset discovered early** once unblocked — priority hints (`WEB.01.07`, Part C).
5. **First paint, then enrich:** shell and above-fold paint first; stream the rest, hydrate and
   defer non-critical JS after the paint that matters.

The canonical blank shell until a 300 KB bundle parses is this recipe inverted: full JS on the
critical path, paint gated on parsing all of it. The fix is rarely a faster bundle — it is moving
the bundle off the path (defer, split, server-rendered shell). Measure the path with a Performance
trace (navigation start → first paint) and fix the longest arrow, in that order, per template.

---

## 3. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Blank shell until 300 KB bundle parses (canonical) | Full app JS on the critical path | Defer/split JS; server-render shell; paint first |
| First paint fast, LCP still slow | Hero discovered late behind blockers | Early hero hint + unblock predecessors (Part C) |
| Optimized in lab, slow for real users | Path measured only on desktop/fast network | Field traces; fix the slowest arrow first |

---

## 4. Do / Don't

**Do:** sequence bytes → DOM/CSSOM → paint → defer rest; budget the critical set explicitly.
**Don't:** gate first paint on full hydration or full stylesheet delivery; tune stages out of order.

---

## Sources

- MDN — *Critical rendering path*
- web.dev — *The critical rendering path*, *LCP*

---


# WEB.04.08 · Layout thrashing — expanded explanation

## At a glance

Layout thrashing is the loop **read geometry → write style → read geometry → …**, forcing a
synchronous layout every turn (Part D). It is the most common self-inflicted jank because scroll
and resize handlers invite exactly that shape. Three things:

1. One read/write pair costs one forced layout; a loop pays one per iteration.
2. Scroll/resize fire far more often than frames — unbatched work multiplies.
3. The fix pattern: **read all, write all, once per frame** via `requestAnimationFrame`.

---

## 1. What it is: the loop, seen plainly

```js
scroller.addEventListener("scroll", () => {
  bar.style.top = scroller.scrollTop + "px";  // WRITE: layout dirty
  const h = panel.offsetHeight;               // READ: forced layout
  label.style.width = h + "px";               // WRITE: dirty again
}, { passive: true });
```

Every scroll event — dozens per second, none frame-aligned — pays a full layout of the dirty
tree, then dirties it again. The Performance panel names it directly: repeated “Forced reflow”
entries with your handler in the stack. The same shape hides in resize handlers, animation loops,
and measure→`setState`→re-render cycles in components.

---

## 2. Applying it: handlers schedule, frames execute

```js
let ticking = false;
scroller.addEventListener("scroll", () => {
  if (!ticking) {
    ticking = true;
    requestAnimationFrame(() => {
      const y = scroller.scrollTop;        // READ once
      const h = panel.offsetHeight;        // READ once, batched
      bar.style.transform = `translateY(${y}px)`;  // WRITE once (Part I)
      label.style.width = h + "px";        // WRITE once
      ticking = false;
    });
  }
}, { passive: true });
```

- **Cache what rarely changes:** measure heights via `ResizeObserver`, read the cache in the hot
  path, invalidate deliberately in one place.
- **Prefer transform writes** so even the write side stays off the layout path (Part I).
- **Audit loops/effects** for measure→setState cycles; hoist the measurement out, or accept
  exactly one forced layout per discrete action — never per iteration or per event.

---

## 3. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Scroll handler alternating read/write (canonical) | Per-event forced reflows | rAF-flag batching; read-all/write-all (§2) |
| List renders one row per layout | Measure-then-place inside the loop | Measure once / known row height, write all rows |
| Resize makes the page unusable | Geometry read per resize event | `ResizeObserver` cache + rAF recompute |

---

## 4. Do / Don't

**Do:** schedule in handlers, execute batched reads-then-writes in `requestAnimationFrame`; cache geometry.
**Don't:** read `scrollTop`/`offsetHeight`/`getBoundingClientRect` between writes in handlers or loops.

---

## Sources

- MDN — *`requestAnimationFrame`*, forced synchronous layout
- web.dev — *Rendering performance*, *avoid layout thrashing*

---


# WEB.04.09 · Compositor-only properties — expanded explanation

## At a glance

Some properties apply at the **compositor** to an existing layer texture — no layout, no repaint.
`transform` and `opacity` are the true fast path; `filter` joins **with care**, because changing
it generally repaints its layer. Three things worth carrying away:

1. `transform` and `opacity`: composite-stage only — per frame, nearly free (Part F).
2. `width`/`height`/`top`/`left`/margins/font-size: style + layout + paint **every frame**.
3. `color`/`background`/`box-shadow`: paint only — cheaper, still not compositor-cheap.

---

## 1. What it is: which stage each property touches

| Property animated | Style recalc | Layout | Paint | Composite |
|---|---|---|---|---|
| `transform`, `opacity` | minimal | — | — | **Yes — the whole change** |
| `filter` (value changing) | minimal | — | **Layer repaints** | Then composited |
| `color`, `background-*`, `box-shadow` | minimal | — | Yes | — |
| `width`, `height`, `top`, `left`, `margin`, `font-size` | Yes | **Yes** | Yes | — |

Read the table as a price list: animation cost is the rightmost stage touched, paid per frame.
The canonical accordion — animating `height` — is the bottom row: content reflows and repaints
every frame. Transform caveats, stated plainly: layout still thinks the element is where it was
(siblings do not reflow around it), and a scaled layer may rasterize soft until it settles.

---

## 2. Applying it

- **Default animations to `transform` + `opacity`** (Part F is the layer side). Express slides,
  zooms, and fades in those terms first; reach for layout properties only when semantics demand reflow.
- **Treat `filter` as paint-priced:** animate it on small elements, or pre-render the filtered
  state and cross-fade with `opacity` instead of animating the filter itself.
- **Expansion/accordions:** prefer transform/clip-based reveals where the design allows; where
  true height animation is required, bound it to small subtrees — never long lists at 60 fps.
- **Verify in traces:** the table predicts stage costs; the Performance panel receipts them.

---

## 3. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Animating `height` on an accordion janks every frame (canonical) | Layout + paint per frame | Transform/clip reveal, or bound subtree size |
| `top`/`left` slide at 30 fps | Bottom-row stage cost | `translate()` instead |
| Filter animation hitches, fade is smooth | `filter` repaints its layer per frame | Cross-fade pre-filtered states with `opacity` |

---

## 4. Do / Don't

**Do:** animate `transform`/`opacity` by default; use `filter` deliberately and small; verify by trace.
**Don't:** animate `width`, `top`, `left`, `height`, margins, or font-size for motion.

---

## Sources

- MDN — *CSS transforms*, `opacity`, `filter`, compositing and rendering performance
- web.dev — *Stick to transform and opacity*, *Rendering performance*

---
