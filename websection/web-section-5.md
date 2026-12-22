# WEB.05 · DOM, BOM, and the window model — expanded explanations


---

# WEB.05.01 · DOM is not the HTML source — expanded explanation

## At a glance

The HTML source is the byte stream the server sent. The **DOM is what the parser built from it
and every script has mutated since** — repaired tag nesting, removed nodes, framework-rendered
subtrees, extension injections. Debugging from View Source means debugging a document that no
longer exists. Four things worth carrying away:

1. The parser **repairs** invalid markup (auto-closed `<p>`/`<li>`, foster-parented table content).
2. Scripts **mutate continuously**: `innerHTML` writes, framework renders, ads/trackers, translators.
3. DevTools Elements shows the **live serialized DOM**; View Source shows immutable original bytes.
4. “Present in source, absent in page” is normal — find who removed it, don’t hunt for a phantom.

---

## 1. What it is: two documents, one name

**Source** is static text. **DOM** is a live, mutable tree of `Node` objects (Part B) with event
listeners, form values, scroll positions, and framework bookkeeping attached — none of which
exist in the byte stream. Serializing the live tree (`document.documentElement.outerHTML`) yields
current markup, re-serialized on canonical terms: attribute order/quote normalization, parser
repairs made permanent, and mutations included. It is closer to truth than source, still not the
object graph itself (listeners and JS references do not serialize).

Three forces diverge the two:

- **Parser repair** (web-section-4 Part A): misnested markup is corrected per the HTML tree
  construction rules before scripts ever run — source `<p><div>` becomes siblings, stray table
  text is foster-parented out of the table.
- **Script mutation:** the application itself (Part F scale applies) — a node shipped in HTML and
  removed by a render pass, a `<noscript>`-only branch, lazy hydration replacing server markup.
- **Third-party mutation:** tag managers, A/B tools, grammar/translation extensions rewriting
  text nodes live. In bug reports, “someone changed my DOM” is often literally true.

---

## 2. Applying it

- **Debug in DevTools Elements, never View Source.** Inspect the live node, its attributes as
  parsed, and — via the Event Listeners pane — what is attached to it. A missing attribute in
  Elements that exists in source means a script changed it; the Elements changes are even
  highlighted as modified.
- **Reproduce the divergence deliberately:** toggle JavaScript off to see the server document;
  load with extensions disabled to exclude third-party mutation; add a `MutationObserver` or a
  breakpoint on subtree modification when a node disappears “by itself.”
- **Server-render vs client-render honesty:** if the framework hydrates, compare server HTML,
  first client render, and post-hydration DOM separately — hydration mismatches are exactly the
  source/DOM divergence surfacing as warnings.
- **`document.write` and parser-inserted scripts** can rewrite regions wholesale during parse;
  treat any such legacy path as hostile to this model and remove it (Part D lifecycle).

### Serialization is not identity

`outerHTML`/`innerHTML` getters produce a *string snapshot*, not the node graph: event
listeners, JS-expando properties, scroll positions, and form-control live values (typed text,
checked state set by script) either vanish or serialize misleadingly. Two practical corollaries:
copying a subtree via `innerHTML` clones markup but **not** its listeners or state — rebind
deliberately after any such transplant; and debugging “the attribute says value X” must distinguish
attribute (serialized) from live property (`input.value` can differ from the `value` attribute
after typing — the property is the truth for current state).

---

## 3. Diagnostics

- Diff source vs `outerHTML` in the console for the subtree in question; attribute/value deltas
  name the mutator’s footprint.
- Breakpoint on DOM subtree modification (DevTools → Elements → right-click node) catches the
  exact script/frame stack that removes or rewrites a node.
- Performance panel “Parse HTML” vs “Evaluate Script” timing separates parser repair from JS cost.

---

## 4. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Markup in source absent in page (canonical) | Script removed/replaced it (render pass, flag, A/B test) | Inspect live DOM; trace mutation (above) |
| Layout differs from the HTML you wrote | Parser repaired invalid nesting | Validate nesting; inspect Elements serialization |
| Text changes with no code deploy | Extension/translator/tag-manager mutation | Reproduce clean profile; audit injected scripts |
| Hydration mismatch warnings | Server HTML ≠ first client render | Render identically on both sides; fix the divergent branch |

---

## 5. Do / Don't

**Do**

- Debug against the live DOM in DevTools; treat View Source as archaeology, not ground truth.
- Suspect mutation first when source and page disagree.

**Don't**

- Ship markup fixes verified only in source.
- Assume a node’s current attributes are the ones the server sent.

---

## Sources

- WHATWG HTML Standard — tree construction (parser repair rules)
- MDN — *DOM*, `Node`, `MutationObserver`

---


# WEB.05.02 · Node types — expanded explanation

## At a glance

A DOM tree contains more than elements: text runs, comments, the document itself, fragments,
doctypes. Code written as if every `childNode` were an element breaks on the whitespace between
tags — the exact whitespace pretty-printed HTML guarantees. Four things:

1. `nodeType`: element **1**, text **3**, comment **8**, document **9** (fragment 11, doctype 10).
2. `childNodes` includes **all** node kinds; `children` includes **elements only**.
3. `firstChild` may be a whitespace text node; `firstElementChild` never is.
4. Check `nodeType`/`nodeName` before touching node-specific APIs (`style`, `tagName`, …).

---

## 1. What it is: the node zoo

| `nodeType` | Interface | `nodeName` | Notes |
|---|---|---|---|
| 1 | `Element` | Uppercase tag (`DIV`) in HTML | Only kind with attributes-by-name styling APIs (`tagName`, `classList`) |
| 3 | `Text` | `#text` | Carries character data; whitespace between tags creates these |
| 8 | `Comment` | `#comment` | `<!-- … -->`; invisible in layout, present in traversal |
| 9 | `Document` | `#document` | The root object (`document`); its `documentElement` is `<html>` |
| 10 | `DocumentType` | e.g. `html` | The doctype declaration, `document.doctype` |
| 11 | `DocumentFragment` | `#document-fragment` | Detached container; children move out on insert (Part F batching) |

Element nodes also expose `children`/`firstElementChild`/`nextElementSibling` conveniences that
skip non-element siblings — the traversal vocabulary that assumes elements only. Generic `Node`
APIs (`childNodes`, `firstChild`, `nextSibling`, `parentNode`) see everything.

---

## 2. Applying it

- **Default to element-filtered traversal:** `children`, `firstElementChild`, `nextElementSibling`
  when you mean elements; reach for `childNodes` only when text/comments genuinely matter
  (rich-text editing, whitespace-sensitive serialization).
- **Guard before node-specific access:** `if (node.nodeType === 1)` before `.tagName`, `.style`,
  `setAttribute`. Text nodes have `textContent` but no `classList`; comments have neither.
- **Text access with eyes open:** `textContent` concatenates all descendant text including hidden
  (`display:none`, `<template>` excluded) and script/style text; `innerText` approximates rendered
  text (layout-aware, hidden excluded, forces layout — web-section-4 Part D cost). Pick per intent.
- **Whitespace is data:** pretty HTML’s newlines/indentation are text nodes. Minifiers remove many,
  which is why “works minified, breaks in dev” (or the reverse) points straight at this concept.

### Constants worth memorizing

`Node.ELEMENT_NODE` (1), `TEXT_NODE` (3), `COMMENT_NODE` (8), `DOCUMENT_NODE` (9),
`DOCUMENT_TYPE_NODE` (10), `DOCUMENT_FRAGMENT_NODE` (11). Prefer the named constants over magic
numbers in shared utilities — but recognize the numbers on sight in debugger watches and legacy
code, where `nodeType === 3` silently means “text run, stop treating this as an element.” A
one-line `walk` helper that yields elements only (`if (n.nodeType === 1) yield n`) is the
smallest reusable investment this concept asks for; most traversal bugs die at that boundary.

---

## 3. Diagnostics

- Log `childNodes` with `nodeType`/`nodeName` pairs in DevTools console for the exact subtree.
- Break on the failing traversal line and inspect the actual node encountered — it names itself.
- Compare dev (pretty HTML) vs production (minified) markup when behaviour differs by build.

---

## 4. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Whitespace text node breaks `firstChild` logic (canonical) | Pretty-printed HTML inserts text nodes | `firstElementChild` / filter `nodeType === 1` |
| `undefined is not a function` on `classList` | Code hit a text/comment node | Type-check before element APIs |
| Copied text includes hidden/template content | `textContent` used where rendered text meant | `innerText` (with its layout cost) or explicit filtering |
| Works in prod, breaks in dev (or reverse) | Minifier removed inter-tag whitespace text nodes | Element-only traversal; don’t depend on incidental whitespace either way |

---

## 5. Do / Don't

**Do**

- Traverse with `children`/`*ElementChild`/`*ElementSibling` for element logic.
- Treat whitespace text nodes as expected citizens, not anomalies.

**Don't**

- Assume `childNodes`/`firstChild` are elements.
- Use `textContent` as “visible text” without checking hidden content.

---

## Sources

- MDN — `Node.nodeType`, `Node.childNodes`, `Element.children`, `Node.textContent` vs `innerText`
- WHATWG DOM Standard — `Node` interface and traversal mixins

---


# WEB.05.03 · BOM surface — expanded explanation

## At a glance

The **Browser Object Model** is everything the host browser exposes around the document:
`navigator`, `location`, `history`, `screen`, plus environment queries like `matchMedia`. It is
where capabilities and context live — and where UA sniffing goes to die. Four things:

1. Prefer **feature detection** (`'clipboard' in navigator`, CSS.supports, `@media (hover:…)`)
   over UA string parsing, which freezes, spoofs, and lags reality.
2. `navigator` carries identity/context (language, online, clipboard, hardware hints) with
   privacy-reduced values on modern browsers.
3. `location`/`history` are the URL/navigation facades (web-section Part A).
4. `matchMedia` asks environment questions (dark mode, reduced motion, hover, width) reactively.

---

## 1. What it is: the host-object map

| Object | Carries | Stable-use notes |
|---|---|---|
| `navigator` | `userAgent`, `language`/`languages`, `onLine`, `clipboard`, `geolocation`, `sendBeacon`, `hardwareConcurrency`, `deviceMemory` | UA is frozen/reduced by modern browsers; language list is reliable; clipboard needs secure context + permission |
| `location` | `href`, `protocol`, `host`, `pathname`, `search`, `hash`, `origin`; `assign`/`replace`/`reload` | Setting `href` navigates (full load); see URL anatomy (web-section Part A) |
| `history` | `pushState`/`replaceState`, `back`/`forward`, `length`, `state`; `popstate` events | SPA routing (web-section Part A §5); state survives back/forward within the entry |
| `screen` | `width`/`height` (CSS px of the *screen*), `availWidth/Height`, `orientation`, `colorDepth` | Screen ≠ viewport: layout questions belong to `window.inner*`/`matchMedia`, not `screen` |
| `matchMedia(query)` | `MediaQueryList`: `.matches`, `change` events | Reactive environment: `(prefers-color-scheme)`, `(prefers-reduced-motion)`, `(hover: hover)`, `(min-width: …)` |
| `window` (extras) | `innerWidth/Height`, `devicePixelRatio`, `localStorage` (Part G), dialogs, `scroll*` | `inner*` is the viewport; `devicePixelRatio` explains raster scale (web-section-4 Part E) |

`window` is also the global object: undeclared assignments become its properties, and named
elements become window globals — convenient until a library variable collides with an `id`.

---

## 2. Applying it

- **Feature-detect, never UA-sniff, for capability decisions:** `'webp' in /* via CSS/JS probe */`,
  `CSS.supports('display', 'grid')`, `matchMedia('(hover: hover) and (pointer: fine)')` for
  hover-dependent UI, `navigator.clipboard?.writeText` before offering copy buttons. UA strings
  are frozen snapshots (Chrome’s reduced UA famously claims years-old versions) and spoofed by
  every new browser that wants your legacy path — stable code asks for the feature directly.
- **Read language from `navigator.languages`** (ordered preference list) for negotiation hints
  (web-section-2 Part E, `WEB.02.05`), never from UA parsing.
- **Ask layout questions of the viewport/media**, not `screen`: breakpoints via `matchMedia`,
  size via `innerWidth`/`ResizeObserver` (web-section-4 Part D). `screen.width` does not change
  when the window resizes and lies on multi-monitor setups.
- **Capabilities gated by secure context:** clipboard, geolocation, service workers, `crypto`
  require HTTPS (or localhost); feature-check before calling, and handle permission rejection as
  a normal state, not a crash (error contract, web-section-2 Part I).

### Privacy-shaped BOM values

Several `navigator` values are deliberately coarsened (reduced UA strings, bucketed
`deviceMemory`, capped `hardwareConcurrency` in some engines) because precise values became
fingerprinting surface. Treat any such value as a *hint band*, never an identity: branch UX on
detected capabilities and measured viewport/media state (§2), and expect values to differ across
browsers for the same physical device. Code that needs exact device facts should measure the
consequence it actually cares about (container size, pointer type, motion preference) via
`ResizeObserver`/`matchMedia` rather than inferring it from hardware reports.

---

## 3. Diagnostics

- Console-probe the capability directly (`'clipboard' in navigator`, `matchMedia(…).matches`)
  rather than reading UA documentation.
- Application panel shows storage/permission state behind `navigator` APIs; Network shows what
  `sendBeacon` actually delivered when diagnosing loss.
- Device toolbar in DevTools emulates UA + viewport + DPR together — mismatched emulations are a
  classic “works on my device” factory.

---

## 4. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| UA sniffing where feature detection is stable (canonical) | Version-string parsing across frozen/spoofed UAs | Detect the capability; branch on presence/behaviour |
| Layout breaks on window resize / second monitor | `screen.*` used for viewport questions | `matchMedia` breakpoints, `inner*`, `ResizeObserver` |
| Copy button silently does nothing | Clipboard API absent (non-secure context/permission) | Feature + permission handling, fallback path |
| Dark-mode toggle ignores OS setting | Theme guessed once at load | `matchMedia('(prefers-color-scheme: dark)')` + `change` listener |

---

## 5. Do / Don't

**Do**

- Feature-detect capabilities and query environment via `matchMedia` (with change listeners).
- Treat `navigator.language(s)` and `onLine` as hints the UI can react to, not truths to branch hard.

**Don't**

- Parse UA strings for feature or layout decisions.
- Use `screen` dimensions for responsive layout.

---

## Sources

- MDN — *Window*, `Navigator`, `matchMedia`, `History`, `Screen`
- WHATWG HTML Standard — `window`, origin/proxy and navigation facades

---


# WEB.05.04 · Document lifecycle events — expanded explanation

## At a glance

Which events have fired decides what is safe to touch: elements exist after parsing, styles apply
after CSSOM, subresources settle at `load`. Code that measures, positions, or wires against the
wrong stage produces races that look like flaky bugs. Four (five) things:

1. `DOMContentLoaded`: initial HTML parsed, deferred scripts executed — DOM queryable.
2. `load` (window): all subresources (images, fonts, frames) finished — everything measurable.
3. `readystatechange`: `loading → interactive → complete` on `document.readyState`, for streaming UIs.
4. Script placement is lifecycle strategy: `defer`/modules run pre-`DOMContentLoaded` by design.
5. `pageshow`/`pagehide`/`visibilitychange` govern bfcache and tab-hidden work after load.

---

## 1. What it is: the stage timeline

| Stage signal | Guarantees | Still pending |
|---|---|---|
| Parser reaches a classic `<script>` | DOM above it parsed (Part A) | Everything below; filtering CSS (Part B) |
| `document.readyState === "interactive"` / `DOMContentLoaded` | Full HTML parsed; deferred + module scripts executed | Images, fonts, async scripts, CSS images |
| `window` `load` / `readyState === "complete"` | All subresources in the document finished | Nothing load-blocking; lazy work may continue |
| `pageshow` / `pagehide` | Page entering/leaving bfcache-capable lifecycle | — (bfcache restores with state intact) |

Stylesheets deserve their line: a blocking stylesheet delays both paint (web-section-4 Part B)
and execution of following/deferred scripts, so `DOMContentLoaded` indirectly waits for CSS in the
critical path — but *async/loaded-later* CSS and webfonts can still land after it, changing
metrics underneath early measurements. `document.fonts.ready` settles font-dependent layout (text
metrics, line breaks) separately from both events.

---

## 2. Applying it

- **Wire UI at `DOMContentLoaded`** (or place deferred/module scripts, which run just before it):
  elements exist, layout is computable against applied blocking CSS. This is the default home for
  initialization, listeners, and first measurements.
- **Measure what fonts/images affect at `load` or later:** canvas sizing, masonry repacking,
  scroll-position restoration, third-party widgets expecting final geometry. The canonical failure
  — measuring layout before CSS applies — is measuring at `interactive` against a swap-in
  stylesheet/font that has not landed.
- **Use `readyState` defensively:** scripts execute at many stages; `if (readyState !== 'loading')`
  run-now-else-listen is the standard race-proofing for shared bootstraps.
- **Respect the post-load lifecycle:** pause timers/animations on `visibilitychange` hidden;
  save ephemeral state on `pagehide` (not deprecated `beforeunload`/`unload`, which also block
  bfcache); expect `pageshow` restores to arrive with your in-memory state still warm — revalidate
  stale data instead of assuming a cold start.

### The deferred-script guarantee, precisely

Defer/module scripts execute **after parsing completes, in order, before `DOMContentLoaded`
fires** — making `DOMContentLoaded` the reliable “DOM exists, my scripts have run” barrier for
everything downstream. Two corollaries teams miss: analytics/tags injected *by* those scripts are
not covered by the guarantee (their own insertion races remain), and `load` can precede a slow
*async* script’s execution — “after `load`” is not “after every script” when `async` exists.
Placement (web-section-4 Part A) plus this guarantee is the whole safe-init story; assuming
stronger guarantees is how boot races are born.

---

## 3. Diagnostics

- Log `document.readyState` transitions (`readystatechange`) alongside the failing measurement —
  the race usually names itself.
- Performance panel marks `DOMContentLoaded`, `load`, and first paint separately; align the bug’s
  timestamp to the stage it actually ran in.
- Fonts: `document.fonts.status` / `fonts.ready` when text metrics jump after load.

---

## 4. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Measuring layout before CSS applies (canonical) | Measured at parse/interactive against pending styles/fonts | Measure at/after `DOMContentLoaded` with CSS settled; font-affected metrics at `load`/`fonts.ready` |
| Null element errors at boot | Script ran before its DOM (Part A) | `defer`/end-of-body/`DOMContentLoaded` wiring |
| “Random” occasional layout jump on load | Async font/CSS swapping metrics after first measure | Gate measurement on `fonts.ready`/`load`; size-adjust fallbacks |
| State lost on back-navigation | Cleanup tied to `unload`, bfcache bypassed | `pagehide` handler; design for restore (`pageshow`) |

---

## 5. Do / Don't

**Do**

- Initialize at `DOMContentLoaded`; finalize measurements at `load`/`fonts.ready` as needed.
- Check `readyState` in shared code that may run at any stage.

**Don't**

- Measure, position, or canvas-size against unsettled CSS/fonts.
- Rely on `unload`/`beforeunload` for essential cleanup (bfcache).

---

## Sources

- MDN — `Document` lifecycle, `DOMContentLoaded`, `readystatechange`, Page Lifecycle API
- web.dev — *Page Lifecycle API* (bfcache, freeze/resume)

---


# WEB.05.05 · Live vs static collections — expanded explanation

## At a glance

Some DOM query results are **live views** that mutate underneath your loop; others are **static
snapshots** frozen at query time. Mixing the two models is a reliable source of skipped items,
duplicated work, and the occasional infinite loop. Four things:

1. `getElementsByClassName`/`getElementsByTagName` return **live** `HTMLCollection`s.
2. `querySelectorAll` returns a **static** `NodeList` snapshot.
3. `childNodes`/`children` are live too — they track the current subtree.
4. Convert to a plain array (`Array.from`) before iterating whenever the loop mutates the tree.

---

## 1. What it is: two collection contracts

| API | Returns | Live? | Mutating while iterating |
|---|---|---|---|
| `getElementsByClassName`, `getElementsByTagName` | `HTMLCollection` (elements) | **Yes** | Indices/length shift under you |
| `element.children` | `HTMLCollection` (elements) | **Yes** | Same |
| `node.childNodes` | `NodeList` (all node kinds, Part B) | **Yes** | Same |
| `querySelectorAll` | `NodeList` (elements) | **No — static snapshot** | Safe: snapshot unaffected by edits |
| `document.scripts`, `images`, etc. | `HTMLCollection` | **Yes** | Same live rules |

Liveness is a *view* onto the tree: the collection re-evaluates membership on access. Remove item
0 while iterating forwards and item 1 slides into slot 0 — your counter increments past it (skip).
Append inside the loop and `length` grows with every pass — the canonical infinite loop when the
predicate keeps matching new nodes. Static snapshots have the opposite surprise: nodes added
after the query are simply absent, which is usually what code actually assumed.

---

## 2. Applying it

- **Snapshot before mutating loops:** `Array.from(col)` (or `[...col]`) first, then remove/move
  freely. This is the default reflex for cleanup, tagging, and reordering passes.
- **If you must iterate live**, go **backwards** for removals (indices below the cursor are
  unaffected), or while-loop on `col[0]` for drain patterns.
- **Prefer `querySelectorAll` when a snapshot is the intent** — it is the API whose contract
  matches most mental models; reach for `getElementsBy*` when liveness/performance on huge trees
  is deliberately wanted.
- **`NodeList` ≠ array:** `querySelectorAll` results support `forEach` but not `map`/`filter`;
  convert with `Array.from` at API boundaries, and don’t assume array methods exist on
  `HTMLCollection` (it has none beyond iteration protocol in modern engines).
- Live collections’ `length` in loop conditions re-reads the tree each pass — fine when stable,
  a performance trap on giant mutating trees (Part F budgets apply).

### Iterator forms that make intent obvious

Modern engines support iteration protocol on both collection kinds (`for…of`), which tempts
uniform treatment — resist it where mutation is involved: the *syntax* unifies, the *contract*
does not (§1). Snapshot-then-iterate reads clearly (`for (const el of [...col]) remove(el)`),
while the live-drain idiom (`while (col.length) remove(col[0])`) is correct only when the loop
*intends* to empty the collection. Naming the local variable after the contract
(`liveRows` vs `rowSnapshot`) is a cheap review aid that has prevented more skipped-row bugs
than any deduplication effort.

---

## 3. Diagnostics

- Log `length` inside the loop head for the first failing item — growth/shrinkage names liveness.
- Break on the loop and inspect the collection in the console: live ones show current membership,
  stale indices explain skips immediately.
- MutationObserver on the subtree (Part A) when membership changes from *outside* your code.

---

## 4. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Infinite loop while removing from a live `HTMLCollection` (canonical) | Membership shrinks/grows under forward iteration | Snapshot `Array.from` first, or iterate backwards/`col[0]` drain |
| Every other row skipped during bulk delete | Index shift on live removal | Same snapshot reflex |
| Newly added nodes never processed | Static snapshot assumed live | Re-query, or choose a live API deliberately |
| `col.map is not a function` | `HTMLCollection`/`NodeList` treated as array | `Array.from(col).map(…)` |

---

## 5. Do / Don't

**Do**

- Snapshot (`Array.from`) before any loop that mutates the queried tree.
- Choose live vs static by intent and name it in code (`…Snapshot`).

**Don't**

- Forward-iterate a live collection while removing/appending matches.
- Assume `querySelectorAll` results update after later DOM edits.

---

## Sources

- MDN — `HTMLCollection`, `NodeList`, `querySelectorAll`, `getElementsByClassName`
- WHATWG DOM Standard — live Range/collection semantics

---


# WEB.05.06 · DOM cost model — expanded explanation

## At a glance

Every node costs memory, style-recalculation surface, layout participation, and GC pressure —
and those costs are paid **per frame invalidated**, not once at creation. A 10,000-row table is
not “10,000 rows of HTML”; it is ~50,000 nodes the browser must style, lay out, and keep alive.
Four things worth carrying away:

1. Cost ≈ node count × (memory + style/layout invalidation scope) — depth widens invalidation.
2. **Virtualize** long lists: render the visible window (~tens of rows), recycle DOM nodes.
3. **Batch construction** off-tree (`DocumentFragment`, single `insertAdjacentHTML`/template
   insertion) instead of per-row appends triggering incremental style/layout work.
4. **Reuse nodes** for updates (keyed reuse/recycling) instead of destroy-and-recreate churn.

---

## 1. What it is: where the bill accumulates

**Memory.** Each element/text node, its style data, listeners (Part A), and framework metadata
live in JS/Blink heaps until GC — detached-but-referenced subtrees leak silently (a removed row
still referenced by a closure is a retained cost, not freed).

**Style + layout.** Mutating a node invalidates style for its subtree (selectors re-match,
web-section-4 Part B) and geometry for affected boxes (Part D). Filtering 10,000 rows by toggling
`display` per row = 10,000 style/layout invalidations, however the browser batches them — hence
the canonical freeze. Deep nesting compounds it: a change near the root can invalidate broadly.

**Paint/raster.** More nodes painting = more display items/tiles (web-section-4 Part E), and
scrolling a giant non-composited tree re-rasterizes constantly. Lighthouse’s “Avoid an excessive
DOM size” audit (roughly: total elements, depth, and children-per-parent thresholds) is this
budget made numeric.

---

## 2. Applying it

- **Virtualize long lists** (tables, feeds, logs): render only the viewport window plus overscan,
  recycling row elements as they scroll out. A filter then operates on *data* (thousands of items,
  cheap) and renders tens of nodes — the 10k-freeze inverts.
- **Build in fragments, attach once:** construct rows inside a `DocumentFragment` (or one parsed
  `innerHTML`/`<template>` clone) and append a single time; per-node `appendChild` into the live
  tree pays incremental style/layout each insertion.
- **Reuse over recreate:** keyed updates patch text/attributes of existing nodes; recycling pools
  for virtual rows. Full `innerHTML` rewrites of large subtrees discard listeners/state and force
  total reparse/repaint — reserve for genuinely wholesale replacement.
- **Keep depth shallow and delegation central:** shallow trees shrink invalidation scope; one
  delegated listener on a container replaces thousands per-node listeners (memory + registration).
- **Measure:** DOM node count/depth in Lighthouse and Performance memory; count before/after data
  operations in DevTools (Memory → snapshots diff detached trees).

### Depth is a multiplier, not a detail

Two trees with equal node counts cost differently when one is deep: style matching walks ancestor
chains (web-section-4 Part B), layout invalidations climb, and selector specificity fights grow
with nesting. Flattening presentational wrapper `<div>`s — the classic “div soup” from component
composition — is therefore a performance fix with no visual change budget: audit max-depth in
Lighthouse’s DOM-size audit alongside raw counts, and treat wrapper-removal (fragments,
`display: contents` where semantics allow) as part of virtualization work, not cosmetic cleanup.

---

## 3. Diagnostics

- Performance trace during filter/search: long style/layout tasks inside the data operation name
  the DOM as the cost, not the predicate.
- Memory snapshots: growing detached `Detached <div>` counts after navigation = retention leak,
  the silent half of this budget.
- `document.querySelectorAll('*').length` and max-depth in console for a quick census.

---

## 4. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| 10,000-row table freezes tab on filter (canonical) | ~50k nodes styled/laid out per keystroke | Virtualize; filter data, render window (§2) |
| Slow incremental list growth | Per-row live appends, repeated style/layout | Fragment batching, single attach |
| Tab memory climbs across SPA navigations | Detached subtrees retained by closures/listeners | Release references on teardown; snapshot-diff to find retainers |
| Scroll jank on huge pages | Paint/raster over giant non-composited tree | Virtualize/window; `content-visibility` (web-section-4 Part D) |

---

## 5. Do / Don't

**Do**

- Virtualize unbounded lists; batch-build off-tree; reuse/recycle nodes; delegate events.

**Don't**

- Render unbounded data as DOM and filter it with per-node style/display toggles.
- Rebuild large subtrees via repeated `innerHTML` on every keystroke.

---

## Sources

- MDN — `DocumentFragment`, `appendChild`, virtual scrolling patterns
- web.dev/Lighthouse — *Avoid an excessive DOM size*, rendering performance

---


# WEB.05.07 · Shadow DOM boundaries — expanded explanation

## At a glance

A shadow root is a **separate, encapsulated DOM tree** attached to a host element: document
styles do not pierce inward by default, document selectors do not reach inside, and events are
*retargeted* as they cross the boundary. Component styling APIs therefore have to be designed,
not assumed. Four things worth carrying away:

1. Styles do **not** cross: outer CSS needs custom properties, `::part`, or `:host` contracts.
2. Events **retarget**: outside listeners see the host as `target`; `composedPath()` reveals the truth.
3. `::part(name)` exposes named internals for styling; custom properties inherit *through* the boundary.
4. Projected light-DOM children are styled from inside via `::slotted()`.

---

## 1. What it is: one host, two trees

`attachShadow({mode:'open'|'closed'})` creates a shadow tree invisible to document queries
(`document.querySelector` stops at the host; only `host.shadowRoot` — open mode only — reaches
in). The flattened tree composes shadow content with slotted light-DOM children at `<slot>`
points, and *that* composed tree is what renders. Encapsulation cuts both ways deliberately:

- **Styling inward:** document rules do not match shadow elements (no leaking in), and shadow
  rules do not match outside. Inheritance and CSS custom properties **do** cross — variables set
  on/above the host inherit into the shadow tree, which is the primary theming channel.
- **Events outward:** bubbling events crossing the boundary are retargeted so outside listeners
  see `event.target === host` (their world contains no shadow nodes). Only `composed: true`
  events cross at all; `composedPath()` returns the real composed chain for listeners that need it.
- **Slots:** light-DOM children assigned to `<slot>` are styled by the *outer* document (they
  live there) but positioned by the shadow tree; `::slotted()` lets the component style them from
  inside, within narrow selector limits.

---

## 2. Applying it: the component styling API

- **Custom properties are the design tokens across the boundary:** `--button-bg`, `--button-fg`
  defined by the consumer, consumed inside — inherit-through is *the* sanctioned theming channel.
- **`::part(name)`** (with `part="name"` on internal elements) exposes specific internals for
  consumer styling without opening the whole tree: styling *this* internal scrollbar/button,
  not global reach.
- **`:host` / `:host(.class)` / `:host-context(…)`** style the host from inside based on its
  external classes/ancestors — the mirror contract.
- **Events:** dispatch `composed: true, bubbles: true` for component-level events consumers must
  hear; handlers outside must read `composedPath()` if they need the inner originating element,
  and must not expect inner `target`s (retargeting would leak encapsulation by design).
- **Form/focus participation** (`delegatesFocus`, form-associated custom elements) is boundary
  plumbing to configure explicitly when the component wraps inputs — defaults do not guess right.

### Testing inside the boundary

Component tests must query through the boundary the way consumers do: `shadowRoot.querySelector`
from inside-facing test code validates internals, but contract tests should assert the *public*
surface — custom properties applied, `::part` targets reachable, composed events received with
expected `composedPath()`, slotted content assigned (`slot.assignedElements()`). A suite that only
pierces the shadow root certifies implementation details and lets the actual API (the thing
consumers depend on) rot unobserved — the encapsulation version of testing privates.

---

## 3. Diagnostics

- Elements panel shows shadow trees under hosts (nested, expandable) — their absence in *document*
  queries is the boundary working, not a bug.
- “Why doesn’t this CSS apply?” → check whether the rule targets shadow internals from outside:
  it cannot, by design; use `::part`/custom properties instead.
- Event inspection: log `composedPath()` to see retargeting vs. the true internal origin.

---

## 4. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Global CSS silently fails to reach internals (canonical) | Document selectors stop at the shadow root | Custom properties theming; `::part` for targeted internals |
| Outside listener gets wrong `target` | Retargeting presents the host | `event.composedPath()` when the inner node is needed |
| Component event never heard outside | Dispatched without `composed: true` | Set `composed` (and `bubbles`) explicitly |
| Consumer can’t style slotted content from component side | Light DOM styled outside; needs `::slotted()` inside | Provide `::slotted` hooks + custom-property defaults |

---

## 5. Do / Don't

**Do**

- Design the boundary API: custom properties, `::part` names, `:host` states, composed events.

**Don't**

- Reach for global selectors, deep querySelector piercing, or closed-mode secrecy as a styling strategy.
- Assume `event.target` inside listeners outside the tree is the real originating node.

---

## Sources

- MDN — *Shadow DOM*, `::part`, `::slotted`, `:host`, event retargeting/`composedPath()`
- WHATWG DOM Standard — shadow trees, flattened tree, event dispatch

---
