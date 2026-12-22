# D03 · CSS core — §6 expanded explanations

> Companion to `03-css-core.md` §6 (Color, backgrounds, gradients — 12 concepts).
> IDs and priorities match the compact ledger; IDs are stable.
> Compatibility notes verified December 2026 (Chrome 158 in-app browser, MDN, W3C drafts) — re-verify before citing as current.
> Scope: §6 only.
> Corrections to the compact ledger are recorded in the verification notes at the end; the ledger itself is unchanged.

## Contents

- `CSS.06.01` · Color notation [P1]
- `CSS.06.02` · Perceptual color space [P0]
- `CSS.06.03` · Semantic color roles [P0]
- `CSS.06.04` · Alpha and overlays [P1]
- `CSS.06.05` · linear-gradient [P1]
- `CSS.06.06` · radial/conic gradients [P2]
- `CSS.06.07` · background-size and position [P1]
- `CSS.06.08` · Multiple backgrounds [P2]
- `CSS.06.09` · backdrop-filter [P2]
- `CSS.06.10` · Dark mode color strategy [P0]
- `CSS.06.11` · Opacity vs alpha [P1]
- `CSS.06.12` · Color contrast mechanics [P0]

---

### CSS.06.01 · Color notation [P1]

**What it is:** The `<color>` data type and the notations that produce it: named and system colors, hex (`#RGB`, `#RGBA`, `#RRGGBB`, `#RRGGBBAA`), the sRGB functions `rgb()`, `hsl()`, `hwb()`, the CIELAB functions `lab()`/`lch()`, the Oklab functions `oklab()`/`oklch()`, `color()` for predefined and custom spaces, `device-cmyk()`, plus `currentColor`, `transparent`, `color-mix()`, `light-dark()`, and relative color syntax (`rgb(from var(--c) r g b)`).

**Why it matters:** Notation is the storage format of the design system. If one brand blue exists as hex, `rgb()` and `oklch()`, the values drift and no single edit updates them. Notation also decides gamut: hex and `rgb()` are sRGB, while `oklch()` and `color(display-p3 …)` can describe wider colors. And alpha inside a color is not the same mechanism as `opacity` (see `CSS.06.11`).

**What it does:** Every notation parses to a color value with a color space and optional alpha. Computed values serialize in their own space (an `oklch()` stays `oklch()`; `transparent` serializes as `rgba(0, 0, 0, 0)`). Modern syntax is space-separated with a slash before alpha and `none` for missing components; the legacy comma syntax survives only for `rgb()`/`rgba()`/`hsl()`/`hsla()` web compatibility.

**How it works:** A color function maps channel values into a color space. In modern syntax numbers and percentages may be freely mixed; alpha is a number 0–1 or a percentage. `none` marks a missing component, which is carried forward during interpolation instead of being treated as zero. `currentColor` resolves to the used value of `color` (on the `color` property itself it behaves like `inherit`). Relative color syntax destructures an origin color after `from` and outputs a new one, so a hover state can be derived from a token instead of hand-tuned.

**Syntax & example:**
```css
:root {
  --brand: #2563eb;                                     /* primitive, sRGB hex */
  --brand-hover: oklch(from var(--brand) calc(l - 0.06) c h);
  --overlay: rgb(15 23 42 / 0.55);                       /* alpha for scrims */
  --text-muted: light-dark(#475569, #94a3b8);
}

.icon {
  color: currentColor;                                  /* follows inherited color */
  fill: currentColor;
}
```

**Common mistakes:**
- Three notations for the same brand blue, then editing only one.
- Using alpha in a color where `opacity` was meant (or vice versa).
- Assuming `hsl()` hue equals `oklch()` hue for the same color.
- Writing legacy comma syntax in new code, or forgetting the slash before alpha.
- Expecting `currentColor` to be a fixed color; it follows `color` inheritance.

**Related concepts:** `CSS.06.02` perceptual color space · `CSS.06.03` semantic color roles · `CSS.06.11` opacity vs alpha · `CSS.08.01` custom property syntax.

**Sources:** CSS Color 4 §4–7, §12; CSS Color 5 (relative color syntax); MDN `<color>`; in-app browser checks (Chrome 158, Dec 2026).

---

### CSS.06.02 · Perceptual color space [P0]

**What it is:** A color space whose coordinates track human perception rather than device math. OKLab is the rectangular perceptual space; OKLCH is its polar form: `L` lightness, `C` chroma, `H` hue angle. `L` is perceived lightness, not HSL's arithmetic lightness.

**Why it matters:** Ramps and data colors must be even to the eye. HSL's `L` is `(max + min) / 2`, so `hsl(60 100% 50%)` (yellow) and `hsl(240 100% 50%)` (blue) share `L: 50%` yet read as very different brightness. A "500" that outshines its "600" makes charts lie and hierarchies collapse.

**What it does:** Even `L` steps read as even brightness steps. `C` controls colorfulness and `H` the hue family. Hue angles are space-specific: sRGB blue is 240° in `hsl()` but about 264° in `oklch()`.

**How it works:** sRGB → linear → cone response (LMS) → cube-root non-linearity → opponent axes (`L`, `a`, `b`); the polar form is `C = hypot(a, b)`, `H = atan2(b, a)`. `L` runs 0 (black) to 1 (white). `C` is 0 at gray; 100% equals 0.4 (not 1), and practical values stay under ~0.5. Out-of-gamut values are gamut-mapped by CSS: hold `L` and `H`, binary-search `C` down in OKLCH, judging the result with `deltaEOK` where one just-noticeable difference is 0.02, so hue shifts stay unnoticeable instead of clipping. Interpolation can leave the gamut even when both endpoints are inside it. A good ramp therefore holds hue steady, peaks chroma mid-ramp, and tapers it toward the ends.

**Syntax & example:**
```css
:root {
  --brand-100: oklch(0.95 0.02 255);
  --brand-300: oklch(0.80 0.11 255);
  --brand-500: oklch(0.62 0.17 255);
  --brand-700: oklch(0.45 0.14 255);
  --brand-900: oklch(0.28 0.08 255);
}

/* live: oklch(0.5 100% 0) computes to oklch(0.5 0.4 0) */
```

**Common mistakes:**
- Building ramps in HSL and shipping uneven steps.
- Assuming 100% chroma equals 1.
- Treating `oklch()` hue like `hsl()` hue when porting colors.
- Ignoring gamut mapping and wondering why saturated values render duller on sRGB.
- Forgetting that polar interpolation can produce out-of-gamut midpoints.

**Related concepts:** `CSS.06.01` color notation · `CSS.06.04` alpha and overlays · `CSS.06.10` dark mode strategy.

**Sources:** CSS Color 4 §12 (OKLab/OKLCH), §14.2 (CSS gamut mapping, JND 0.02); MDN `oklch()`; in-app browser checks (Chrome 158, Dec 2026).

---

### CSS.06.03 · Semantic color roles [P0]

**What it is:** A naming layer that assigns colors to decisions, not values: `--color-bg`, `--color-surface`, `--color-border`, `--color-text`, `--color-accent`, `--color-success|warning|danger|info` — consumed by components.

**Why it matters:** Components that read roles can be re-themed without touching components; a rebrand edits the role layer. When components use raw ramps instead, dark mode gets patched per component and drifts out of sync.

**What it does:** Separates intent from value. `light-dark()` picks a value from the active scheme; `[data-theme="dark"]` overrides roles in a subtree; `color-scheme` tells the UA which schemes are supported so native widgets (form controls, scrollbars, canvas) follow.

**How it works:** Three layers: primitive (`--blue-500`) → semantic role (`--color-accent`) → component token (`--button-bg`). Custom properties inherit, so an override on an ancestor reaches descendants; `@property` registers type, `inherits`, and `initial-value`. Roles should be complete pairs (surface + on-surface) so contrast is decided once, not per component.

**Syntax & example:**
```css
:root {
  color-scheme: light dark;
  --color-bg: light-dark(#ffffff, #0b0f14);
  --color-surface: light-dark(#f8fafc, #141a21);
  --color-text: light-dark(#0f172a, #e6edf5);
  --color-accent: light-dark(#2563eb, #60a5fa);
}

[data-theme="dark"] {
  color-scheme: dark;
  /* role overrides for tenants or manual toggles */
}
```

**Common mistakes:**
- Role names that encode values (`--gray-3` used as a role).
- Components reaching into primitives instead of roles.
- Missing "on-" pairs, so contrast is re-decided per component.
- Patching dark mode component by component.

**Related concepts:** `CSS.06.10` dark mode strategy · `CSS.06.04` alpha and overlays · `CSS.08.05` token layering.

**Sources:** MDN Using CSS custom properties, `light-dark()`, `color-scheme`; CSS Color 5; Material dark-theme guidance; in-app checks (Chrome 158, Dec 2026: `light-dark()` resolves light under `normal`/`light`, dark under `dark`).

---

### CSS.06.04 · Alpha and overlays [P1]

**What it is:** Transparency carried in the alpha channel of a color (`rgb(15 23 42 / .55)`, `oklch(… / .4)`, `transparent`), used for scrims, overlays, disabled states, and tints. `color-mix()` derives such values from existing colors.

**Why it matters:** Overlays must guarantee text contrast against whatever is behind them. Wrong assumptions about percentages or backdrops produce unreadable text that looks fine on one page and fails on another.

**What it does:** Blends the source color over the backdrop per pixel. The effective color depends on the backdrop, so contrast is a property of the composite, not of the declared color.

**How it works:** Source-over compositing: `result = αs·Cs + (1 − αs)·Cb`. Interpolation is done with premultiplied alpha, so fading a color does not bleed toward transparent black. `color-mix(in <space>?, c1 p1?, c2 p2?)`: the interpolation space is optional in the current spec (defaults to `oklab`); percentages are normalized to 100; when the declared percentages sum below 100%, an alpha multiplier equal to the sum is applied to the result. In polar spaces mixing is order-dependent, and hue defaults to `shorter` (`longer`, `increasing`, `decreasing` available).

**Syntax & example:**
```css
.hero__copy {
  /* scrim protects text over any image or photo */
  background: linear-gradient(
    to top,
    rgb(2 6 23 / .85),
    rgb(2 6 23 / 0)
  );
}

/* live: color-mix(in srgb, red 30%, blue 30%)
   computes to color(srgb 0.5 0 0.5 / 0.6)  — the 60% sum is the alpha */
```

**Common mistakes:**
- White text on a 40% overlay over a bright image.
- Assuming `color-mix(red 30%, blue 30%)` is opaque; it is 60% alpha.
- Checking contrast against the ideal backdrop instead of the worst one.
- Using `transparent` as a gradient stop when a same-hue zero-alpha color was meant.

**Related concepts:** `CSS.06.11` opacity vs alpha · `CSS.06.12` contrast mechanics · `CSS.06.05` linear-gradient.

**Sources:** CSS Color 4 §13 (interpolation), CSS Color 5 §color-mix; MDN `color-mix()`; in-app checks (Chrome 158, Dec 2026).

---

### CSS.06.05 · linear-gradient [P1]

**What it is:** `linear-gradient()` generates an `<image>` by interpolating colors along a gradient line and painting perpendicular bands of color.

**Why it matters:** It provides depth, branded surfaces, scrims and skeleton shimmer. It is also the fastest route to the generic "AI slop" hero when used as the entire identity.

**What it does:** Has no intrinsic size and fills the box it is painted into. Being an `<image>`, it cannot be used where a `<color>` is required (`background-color`).

**How it works:** Direction defaults to `to bottom` (180deg); if unpositioned, the first stop sits at 0% and the last at 100%; a `<color-hint>` moves the transition midpoint; stops can be double-positioned for hard edges; `repeating-linear-gradient()` tiles. Interpolation honors an optional `<color-interpolation-method>`; per CSS Images 4, when omitted the interpolation space is the default, Oklab (older engines interpolated in sRGB, so specify `in srgb` or `in oklch` when the result matters). Alpha interpolation is premultiplied. Banding appears on wide, low-delta gradients; grain or dither hides it.

**Syntax & example:**
```css
.hero {
  background-image:
    linear-gradient(to bottom, rgb(2 6 23 / 0) 40%, rgb(2 6 23 / .8)),
    linear-gradient(in oklch 120deg, oklch(0.55 0.16 255), oklch(0.72 0.12 200));
}

.skeleton {
  background: linear-gradient(in oklab 100deg,
    var(--surface) 20%, var(--surface-raised) 40%, var(--surface) 60%);
}
```

**Common mistakes:**
- The purple-blue gradient as the entire brand.
- `transparent` as a stop (it is transparent black); use the same hue at 0 alpha.
- Relying on the default interpolation space across engine versions.
- Animating `background-position` instead of a transform-based shimmer.
- Text over a busy gradient without a scrim.

**Related concepts:** `CSS.06.06` radial/conic gradients · `CSS.06.08` multiple backgrounds · `CSS.06.04` alpha and overlays.

**Sources:** CSS Images 4 §3.1; CSS Color 4 §13; MDN `linear-gradient()`; in-app checks (Chrome 158, Dec 2026: `in oklch`/`in oklab` supported).

---

### CSS.06.06 · radial/conic gradients [P2]

**What it is:** `radial-gradient()` (colors radiate from an origin) and `conic-gradient()` (colors sweep around a center by angle).

**Why it matters:** They produce glow and spotlight (radial) and charts, gauges, progress rings, and spinners (conic) without images or SVG.

**What it does:** Both are `<image>` values and layer like any background. Radial gradients draw concentric shapes; conic gradients draw angular wedges.

**How it works:** `radial-gradient` defaults: position `center`, shape `ellipse`, size `farthest-corner`; size keywords are `closest-side`, `closest-corner`, `farthest-side`, `farthest-corner`, and a circle accepts an explicit radius. `conic-gradient`: `from <angle>` rotates the sweep clockwise; `at <position>` defaults to center; stops are angles/percentages around the sweep. Conic gradients are the natural source for pie charts and color wheels; masking the middle turns one into a ring.

**Syntax & example:**
```css
.glow {
  background: radial-gradient(ellipse at top, oklch(0.72 0.12 255 / .35), transparent 60%);
}

.gauge {
  background: conic-gradient(var(--accent) calc(var(--p) * 1%), var(--track) 0);
  border-radius: 50%;
  mask: radial-gradient(farthest-side, #0000 62%, #000 64%);
}
```

**Common mistakes:**
- Animating a conic gradient on scroll or hover (repaint).
- Putting text directly on a gradient background.
- Forgetting the mask for ring shapes.
- Expecting a radial glow to be size-stable without an explicit size.

**Related concepts:** `CSS.06.05` linear-gradient · `CSS.06.08` multiple backgrounds · `CSS.09` animations.

**Sources:** MDN `radial-gradient()`, `conic-gradient()`; CSS Images 4; in-app checks (Chrome 158, Dec 2026).

---

### CSS.06.07 · background-size and position [P1]

**What it is:** `background-size` scales a background image; `background-position` aligns it within the background positioning area.

**Why it matters:** Every hero, avatar, logo, and illustration is cropped by these two. A face cropped out on mobile is a bug here, not in the markup.

**What it does:** Together they decide what part of an image is visible at each aspect ratio. `background-origin` (default `padding-box`) defines where the image is placed, and `background-clip` (default `border-box`) defines where it is painted.

**How it works:** `background-position` initial value is `0% 0%` (`left top`) — not `center`. Percentages resolve against `(positioning area − image size)` per axis, which is precisely why `50%` centers; with a single value the second axis is `center`. `background-size` initial value is `auto`; `cover` fills the box and crops, `contain` fits the whole image and leaves gaps that show `background-color`; a length/percentage pair sizes each axis. The `background` shorthand resets every sub-property to initial (verified live for `background-position`), so a later shorthand silently discards earlier longhands.

**Syntax & example:**
```css
.hero {
  background-image: url(hero.avif);
  background-size: cover;
  background-position: center 30%;   /* keep the subject, not just the middle */
}

.logo {
  background-size: contain;          /* never crop a mark */
  background-position: center;
  background-repeat: no-repeat;
}
```

**Common mistakes:**
- Believing `center` is the default; the initial value is `0% 0%`.
- Using `cover` on logos (crops the mark) or `contain` on photos (letterboxes).
- One `background-size` for several layers.
- Forgetting that a later `background` shorthand resets position and size.

**Related concepts:** `CSS.06.08` multiple backgrounds · `CSS.06.05` linear-gradient · `CSS.07.11` surface hierarchy.

**Sources:** MDN `background-position`, `background-size`, `background`; CSS Backgrounds 3; in-app checks (Chrome 158, Dec 2026: initial `0% 0%`; single `50%` computes `50% 50%`; size initial `auto`).

---

### CSS.06.08 · Multiple backgrounds [P2]

**What it is:** A comma-separated list of background layers on one element.

**Why it matters:** It layers texture without extra DOM: photo + scrim + noise, gradient over pattern, image over color.

**What it does:** Stacks independent images in one paint. Each layer has its own size, position, repeat, and clip values.

**How it works:** The first layer paints on top and the last at the back; only the last layer may include a `background-color`. Per-layer sub-property values map by index, and a shorter list repeats cyclically across layers. `background-blend-mode` blends layers with each other. Compatibility note (Dec 2026): Chrome 158 does **not** reset `background-blend-mode` via the `background` shorthand, although MDN lists it as a reset-only sub-property — do not rely on the reset.

**Syntax & example:**
```css
.hero {
  background:
    linear-gradient(to top, rgb(2 6 23 / .75), rgb(2 6 23 / 0)),
    url(hero.avif) center / cover no-repeat,
    #020617;
}
```

**Common mistakes:**
- Putting the color layer first: `background: red, url(x)` is invalid (live-verified); only the last layer takes a color.
- Assuming every layer shares one size or position.
- Text over a busy photo without a scrim layer.
- Depending on the `background` shorthand to reset blend modes.

**Related concepts:** `CSS.06.05` linear-gradient · `CSS.06.07` background-size and position · `CSS.07.11` surface hierarchy.

**Sources:** MDN Using multiple backgrounds, `background`; CSS Backgrounds 3; in-app checks (Chrome 158, Dec 2026).

---

### CSS.06.09 · backdrop-filter [P2]

**What it is:** A filter graph (`blur()`, `saturate()`, `brightness()`, …) applied to the content painted behind an element, not to the element itself.

**Why it matters:** Frosted glass is the standard affordance for overlays that must convey depth while keeping context visible. Without a functional reason it is decoration, and it is one of the more expensive effects on the web.

**What it does:** Samples the backdrop, filters it, and composites the element (with its own background and content) over the result.

**How it works:** The element's own background must be transparent or partially transparent, otherwise there is nothing to see through. Per Filter Effects 2, a value other than `none` creates **both** a stacking context and a containing block for absolute/fixed descendants (unless the element is the document root). The backdrop root defines what is sampled, and transforms between the element and the root are inverted when sampling. Cost scales with blurred area and radius. Baseline 2024; support is recent enough that a fallback is mandatory.

**Syntax & example:**
```css
.panel { background: rgb(255 255 255 / .7); }

@supports ((backdrop-filter: blur(12px)) or (-webkit-backdrop-filter: blur(12px))) {
  .panel {
    background: rgb(255 255 255 / .45);
    -webkit-backdrop-filter: blur(12px) saturate(1.4);
    backdrop-filter: blur(12px) saturate(1.4);
  }
}
```

**Common mistakes:**
- An opaque background, so the effect does nothing.
- Blurring a full-screen fixed nav and janking on scroll.
- No `@supports` fallback and no opaque-enough alternative.
- Assuming it filters the whole page rather than the backdrop root.

**Related concepts:** `CSS.06.11` opacity vs alpha · `CSS.10.02` stacking contexts · `CSS.07.08` filter functions.

**Sources:** Filter Effects 2 §2–3; MDN `backdrop-filter`; Baseline status (newly available, 2024) checked Dec 2026.

---

### CSS.06.10 · Dark mode color strategy [P0]

**What it is:** A second mapping of semantic color roles for dark environments — not an inversion of the light theme.

**Why it matters:** Inverting light tokens looks wrong: pure white on pure black halates, saturated primaries blow out, and images glare. Users also expect their OS preference to be respected.

**What it does:** Swaps role values under a dark scheme while components stay untouched. Keeps hierarchy (elevation, states, contrast) intact across both schemes.

**How it works:** Remap roles, don't invert components. Use near-black backgrounds rather than pure black; express elevation as lighter surfaces (Material: dark grey rather than black, higher elevation = lighter surface). Desaturate primaries so body text keeps 4.5:1 at every elevation, keep saturated color for small accents, lift accent lightness, and use off-white text. Drive the default from `prefers-color-scheme`, let a manual override win, declare `color-scheme` for native widgets, and use `light-dark()` for scheme-aware values. Set the theme before first paint with an inline script and keep `<meta name="theme-color">` in sync.

**Syntax & example:**
```html
<script>
  const saved = localStorage.getItem("theme");
  const dark = saved
    ? saved === "dark"
    : matchMedia("(prefers-color-scheme: dark)").matches;
  document.documentElement.dataset.theme = dark ? "dark" : "light";
</script>
```
```css
:root { color-scheme: light; --color-bg: #fff; --color-text: #0f172a; }

[data-theme="dark"] {
  color-scheme: dark;
  --color-bg: #0b0f14;      /* near-black, not #000 */
  --color-surface: #141a21; /* elevation = lighter */
  --color-text: #e6edf5;    /* off-white, not #fff */
  --color-accent: #60a5fa;  /* lifted for dark */
}
```

**Common mistakes:**
- Pure white text on pure black.
- Inverting images instead of dimming or replacing them.
- Patching dark mode per component.
- A flash of the wrong theme on load.
- Ignoring the OS preference or the manual override.

**Related concepts:** `CSS.06.03` semantic color roles · `CSS.06.12` contrast mechanics · `CSS.08.07` theme switching.

**Sources:** MDN `prefers-color-scheme`, `color-scheme`, `light-dark()`; Material dark-theme guidance; web.dev "prefers-color-scheme"; in-app checks (Chrome 158, Dec 2026).

---

### CSS.06.11 · Opacity vs alpha [P1]

**What it is:** Two different transparency mechanisms: the `opacity` property (the whole element and its subtree) and the alpha channel of a color (one paint).

**Why it matters:** Choosing wrong produces "the child can't un-fade", accidental stacking contexts, and performance surprises.

**What it does:** `opacity` fades an element and everything inside it as a group; alpha fades only the paint it is set on.

**How it works:** `opacity` applies to the element as a whole, including contents. It is not inherited, but the flattened group is composited with one value, so no child can be more opaque than the group result. Any value below 1 creates a stacking context, and stacking contexts are isolated groups (CSS Compositing 1), so blending does not continue past them. `opacity: 0` keeps the element in the DOM, focusable and hit-testable (live-verified with `elementFromPoint`). Alpha on `background`/`color` affects only that paint; MDN explicitly recommends an alpha background to fade just the background. Animating `opacity` is the exception to the transform/opacity rule because it stays on the compositor.

**Syntax & example:**
```css
.dialog[aria-hidden="true"] { opacity: 0; pointer-events: none; }

.text-muted { color: rgb(15 23 42 / .6); }  /* fade text only */

.icon-button {
  background: rgb(37 99 235 / .12);         /* tinted background, not opacity */
}
```

**Common mistakes:**
- Muting text with container `opacity` instead of an alpha color.
- Expecting a child's `opacity: 1` to restore full opacity.
- Using `opacity` for a background-only fade.
- Leaving `opacity: 0` overlays interactive.

**Related concepts:** `CSS.06.04` alpha and overlays · `CSS.10.02` stacking contexts · `CSS.09.13` animation performance.

**Sources:** MDN `opacity`; CSS Compositing 1 §3; in-app checks (Chrome 158, Dec 2026: opacity-0 element still hit-tested).

---

### CSS.06.12 · Color contrast mechanics [P0]

**What it is:** The WCAG contrast ratio between two colors, and the thresholds that make text and UI perceivable.

**Why it matters:** Legibility, accessibility, and legal exposure. Gray-on-gray helper text at 2.8:1 fails AA even when it "looks designed".

**What it does:** Quantifies the difference in relative luminance between foreground and background, independent of hue, so it can be checked before shipping.

**How it works:** Ratio = `(L1 + 0.05) / (L2 + 0.05)`, lighter over darker, ranging 1:1–21:1. Relative luminance = `0.2126 R + 0.7152 G + 0.0722 B` after linearizing each sRGB channel (`c / 12.92`, or `((c + 0.055) / 1.055)^2.4` above 0.04045). WCAG 2.2 AA requires 4.5:1 for normal text; 3:1 for large text (≥18pt ≈ 24px, or ≥14pt bold ≈ 18.66px); 3:1 for UI components and graphical objects (SC 1.4.11); AAA is 7:1 (4.5:1 large). Exceptions: inactive components, pure decoration, logotypes. Measure against the actually rendered backdrop: composite alpha first, and sample gradients/images at their worst point. APCA (an `Lc` value, perceptual and polarity-aware) is the proposed alternative discussed for WCAG 3; WCAG 2.x remains the enforceable standard.

**Syntax & example:**
```css
:root {
  --color-text: #0f172a;        /* on #fff ≈ 17.8:1 */
  --color-text-muted: #475569;  /* on #fff ≈ 7.6:1 */
  --color-border-strong: #64748b; /* on #fff ≈ 4.8:1, clears the 3:1 UI gate */
}
```

**Common mistakes:**
- Gray-on-gray helper text at 2.8:1.
- Measuring against the ideal backdrop instead of the real composite.
- Applying large-text exemptions to normal text.
- Encoding meaning in color alone.
- Forgetting the focus ring needs 3:1 against adjacent colors.

**Related concepts:** `CSS.06.10` dark mode strategy · `CSS.06.04` alpha and overlays · `CSS.07.04` focus rings.

**Sources:** WCAG 2.2 SC 1.4.3, 1.4.6, 1.4.11; MDN `<color>`; APCA documentation; in-app checks (Chrome 158, Dec 2026).

---

## Deep-research verification notes (December 2026)

> Browser-observed evidence and spec cross-checks behind the 12 entries above. Live results are from the in-app browser (Chrome 158, Windows, December 2026) using `CSS.supports()` and `getComputedStyle()` on a blank document; compatibility claims are date-stamped and can change.

- **CSS.06.01 · Color notation.** `<color>` covers named and system colors, hex, the sRGB (`rgb/hsl/hwb`), CIELAB (`lab/lch`) and Oklab (`oklab/oklch`) functions, `color()`, `device-cmyk()`, `currentColor`, `transparent`, `color-mix()` and `light-dark()`. Live: `transparent` computes to `rgba(0, 0, 0, 0)`; `currentColor` on the `color` property resolves to the inherited color (`rgb(0, 0, 0)` on the blank page), i.e. it behaves as `inherit` there. Relative color syntax is supported (`rgb(from red r g b)`, `oklch(from red l c h)` both return true from `CSS.supports`).
- **CSS.06.02 · Perceptual color space.** `L` is perceived lightness (0–1); `C` has no fixed maximum, and 100% equals 0.4. Live: `oklch(0.5 100% 0)` computes to `oklch(0.5 0.4 0)`. Hue angles differ per space: sRGB blue is 240° in `hsl()` and ~264° in `oklch()` (CSS Color 4 uses 264.06° as its example). Out-of-gamut colors are mapped in OKLCH by chroma reduction with binary search and `deltaEOK`; the spec sets one JND at 0.02 with epsilon 0.0001 (CSS Color 4 §14.2).
- **CSS.06.03 · Semantic color roles.** Custom properties inherit; `var()` is usable only in values, never property names, selectors, or media queries; `@property` adds type, `inherits`, and `initial-value`. Live: `light-dark(red, blue)` resolves to `rgb(255, 0, 0)` under `color-scheme: normal` or `light`, and `rgb(0, 0, 255)` under `dark`. `color-scheme` also styles UA widgets (form controls, scrollbars, canvas). Material's dark-theme guidance: dark grey rather than black, elevation as lighter surfaces, desaturated primaries to keep 4.5:1, limited saturated accents.
- **CSS.06.04 · Alpha and overlays.** Interpolation order (CSS Color 4 §13): convert to the interpolation space → carry missing components → fix hues → premultiply → interpolate → un-premultiply; `currentColor` uses its used value. `color-mix()` percentages normalize; a sum below 100% becomes an alpha multiplier. Live: `color-mix(in srgb, red 30%, blue 30%)` computes to `color(srgb 0.5 0 0.5 / 0.6)`; `red 100%, blue 100%` gives `color(srgb 0.5 0 0.5)`; mixing without an explicit space is accepted in Chrome 158 (defaults to `oklab`). Note: CSS Color 5 says `p1 = p2 = 0%` is invalid, yet Chrome 158 computes `color-mix(in srgb, red 0%, blue 0%)` as `color(srgb 0.5 0 0.5 / 0)` — a browser deviation; do not rely on it.
- **CSS.06.05 · linear-gradient.** Direction defaults to `to bottom`; unpositioned stops default to 0% and 100%; color hints move midpoints; gradients are `<image>`s with no intrinsic size. CSS Images 4 §3.1 states: if no `<color-interpolation-method>` is given, the gradient interpolation space is the default, **Oklab** (CSS Color 4), using premultiplied alpha. Live: `linear-gradient(in oklch, …)` and `linear-gradient(in oklab, …)` both pass `CSS.supports`, as does `color-mix(in oklch longer hue, …)`.
- **CSS.06.06 · radial/conic gradients.** `radial-gradient` defaults: position `center`, shape `ellipse`, size `farthest-corner`; size keywords `closest/farthest-side|corner`. `conic-gradient`: `from <angle>` sweeps clockwise; `at <position>` defaults to center; stops are angle-like along the sweep.
- **CSS.06.07 · background-size and position.** Live: `background-position` initial value is `0% 0%`; a single `50%` computes to `50% 50%`; `background-size` initial value is `auto`. Percentages refer to the positioning area minus the image size (MDN). `cover` fills and crops; `contain` fits and leaves gaps. The `background` shorthand reset `background-position` to `0% 0%` in a live check.
- **CSS.06.08 · Multiple backgrounds.** First layer on top, last at the back; only the last layer may include a background color; shorter sub-property lists repeat cyclically. Live: `background: red, url(x.png)` is invalid while `background: url(x.png), red` is valid. Discrepancy: MDN lists `background-blend-mode` as reset by the `background` shorthand, but Chrome 158 kept `multiply` after `background: red` (both inline and via a stylesheet) — treat the reset as unimplemented.
- **CSS.06.09 · backdrop-filter.** Filter Effects 2: an element or its background must be transparent or partially transparent for the effect to be visible; a non-`none` value creates both a stacking context and a containing block for absolute/fixed descendants (unless the element is the document root); the backdrop root defines what is sampled and transforms are inverted when sampling. Baseline 2024 (newly available) as of Dec 2026; `CSS.supports('backdrop-filter', 'blur(4px)')` is true in Chrome 158. Older Safari required the `-webkit-` prefix.
- **CSS.06.10 · Dark mode color strategy.** `prefers-color-scheme` reads the OS/UA preference; `color-scheme` declares support and styles native widgets; `light-dark()` chooses per active scheme (live-checked above). web.dev recommends syncing `<meta name="theme-color">` and inlining the correct theme to avoid a flash. Material: dark grey not black, elevation as lighter surfaces, desaturated primaries, limited accents.
- **CSS.06.11 · Opacity vs alpha.** MDN: `opacity` applies to the element as a whole including its contents, is not inherited, and values below 1 create a stacking context. CSS Compositing 1 treats stacking contexts as isolated groups, so blending stops at an opacity group. Live: an `opacity: 0` element was still returned by `document.elementFromPoint()` — it remains hit-testable. MDN recommends an alpha color on `background` to fade only the background.
- **CSS.06.12 · Color contrast mechanics.** WCAG 2.2: ratio `(L1 + 0.05) / (L2 + 0.05)` between lighter and darker relative luminance, range 1:1–21:1; AA 4.5:1 text, 3:1 large text (18pt / 14pt bold), 3:1 non-text (SC 1.4.11); exceptions for inactive components, decoration, and logotypes; if no background is specified, white is assumed. APCA documentation: perceptual, polarity-sensitive `Lc` values that also account for font size and weight; it is a WCAG 3 candidate, not the current requirement.

### Corrections to the compact §6 ledger (main file unchanged)

- `CSS.06.07` (ledger line): "`center` default" is wrong — the initial `background-position` is `0% 0%` (`left top`); `center` is only a common author choice.
- `CSS.06.04` (ledger line): `color-mix()` is written without a color space. The space is optional in the current spec (defaults to `oklab`), but write it explicitly for clarity and older-engine compatibility.
- `CSS.06.05` (ledger line): no claim is wrong, but the expansion should state that gradient interpolation defaults to Oklab per CSS Images 4, not sRGB.

### Durability into 2027

- **Stable:** contrast formula and WCAG 2.x thresholds, source-over compositing and premultiplied interpolation, the background-position percentage formula and `0% 0%` initial value, multi-layer background rules, gradient geometry defaults, OKLCH channel semantics, opacity group semantics.
- **Stable features with moving details:** `oklch()`, `color-mix()`, `light-dark()` are widely available (Baseline, Dec 2026) but defaults such as the interpolation space have changed recently — always write the space explicitly.
- **Re-verify in 2027:** `backdrop-filter` performance and any further color-function additions (relative color syntax breadth, `contrast-color()`, HDR color functions), and APCA's progress toward WCAG 3.
