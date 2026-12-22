# WEB.08 · Encoding, charsets, internationalization — expanded explanations


---

# WEB.08.01 · UTF-8 everywhere — expanded explanation

## At a glance

Text is bytes plus an **encoding** that maps bytes to characters. UTF-8 is the one encoding that
covers every script, round-trips ASCII unchanged, and is the web’s default: the failure mode is
never “UTF-8 lacks a glyph”, it is one hop in the chain silently using something else. Four
things worth carrying away:

1. **Every hop must agree:** HTML declaration, HTTP `Content-Type`, server templates/files,
   database connection and columns, APIs/JSON — one mismatch corrupts at that boundary.
2. Corruption is **lossy once saved**: wrong-decode → replacement characters (U+FFFD) persisted to
   the database cannot be un-corrupted from the stored text alone.
3. UTF-8 is a superset of ASCII: old ASCII content is valid UTF-8; the reverse is not true.
4. JSON is UTF-8 by definition (no charset parameter needed); JS strings are UTF-16 internally
   and transcode at every I/O boundary — the boundary is where bugs live.

---

## 1. What it is: the chain that must agree end to end

A character travels: source file/editor → build/template → HTTP response bytes →
browser decode → DOM string → form/API submission bytes → server decode → database storage →
re-render bytes → browser decode again. UTF-8 must be the declared+actual encoding at **each**
arrow. The declaration points:

| Hop | Declaration that must say UTF-8 |
|---|---|
| HTML document | Response `Content-Type: …; charset=utf-8` and/or `<meta charset="utf-8">` (Part B precedence) |
| CSS/JS files | `Content-Type` charset (CSS) ; JS files served as text with charset or safely ASCII/UTF-8 |
| API/JSON | UTF-8 by spec; XML needs its declaration to agree |
| Database | Connection charset *and* column/table charset (MySQL: `utf8mb4`, not legacy 3-byte `utf8`) |
| Filenames/mail/forms | `Accept-Charset`/form `accept-charset`, filename encoding conventions per platform |

Two distinct corruptions result from disagreement, worth telling apart in debugging:

- **Mojibake (wrong decode, no loss yet):** UTF-8 bytes decoded as Latin-1/Windows-1252 —
  `₹` becomes `â‚¹`, `é` becomes `Ã©`. If nothing was *saved* yet, fixing the decode recovers the text.
- **Irreversible loss:** wrong decode, then the mojibake string is encoded and stored (or U+FFFD
  replacement characters were written). The original codepoints are gone; recovery needs backups
  or the pre-corruption source. Most “irreversibly corrupt” incidents are this second shape.

Storage nuance worth naming once: MySQL’s historical `utf8` is a 3-byte subset that *rejects or
truncates* 4-byte characters (most emoji, some CJK extension) — `utf8mb4` is full UTF-8. Postgres
uses database/server encoding (`UTF8`) with client-encoding per connection. The principle is
identical: connection charset ≠ column charset mismatches corrupt silently at insert time.

---

## 2. Applying it

- **Standardize the declaration at every hop in §1 and verify, don’t assume:** response headers in
  DevTools, `SHOW CREATE TABLE`/column charset in the DB, file encodings in the repo (editorconfig
  `charset = utf-8`, CI lint for non-UTF-8 sources), API contract tests with non-ASCII fixtures
  (names with diacritics, CJK, emoji, currency symbols ₹/€/¥).
- **Transmit safely:** forms submit in the document’s encoding — with UTF-8 declared, submissions
  are UTF-8 bytes; ensure the server decodes as UTF-8 *before* storage (a Latin-1-decoding server
  converts correct UTF-8 into stored mojibake in one request).
- **Never transcode through a lossy middle:** “convert to Latin-1 for safety” destroys everything
  outside Latin-1 permanently. If a downstream system genuinely cannot hold UTF-8, the corruption
  must be an explicit, tested transliteration policy — not an accidental decode.
- **Test data strategy:** seed the test DB with the characters production will actually contain
  (user names are the canonical mojibake site — canonical line’s “names and currency symbols”);
  ASCII-only fixtures certify nothing about this concept.

### Boundary audit: prove each arrow once

| Hop | Proof of agreement |
|---|---|
| Repo/editor | `file`/`git` attributes report UTF-8; editorconfig enforces it |
| Build/template | Rendered sample’s bytes decode as UTF-8 (no U+FFFD) |
| HTTP response | Header `charset=utf-8` matches meta, response bytes valid UTF-8 |
| Form/API inbound | Server logs the decoded string correctly for a non-ASCII probe |
| DB connection | Session `character_set_client/results` (MySQL) or `client_encoding` (Postgres) = UTF-8 |
| DB columns | Table/column charset is full UTF-8 (`utf8mb4` where applicable) |

The recurring-prevention habit is a CI round-trip fixture: one string containing diacritics,
CJK, an emoji, and ₹/€ must survive insert → store → render → submit with **byte equality** at
each hop. A failure names its hop by where equality first breaks — which is the audit, automated.
Run the same probe after any driver, proxy, or database migration change: encoding regressions
arrive exactly at those boundaries, silently, in otherwise-green deploys.

### Editorial rule: fix declarations, never text

When mojibake is found in stored data, the repair instinct (“un-garble the strings with a
conversion script”) is almost always wrong twice over: it assumes one uniform wrong decoding
(historical data usually mixed several), and it encodes the corruption deeper. The durable fix
operates on declarations and code paths (§1 audit), quarantines affected rows for source-based
recovery (imports, backups, user re-entry), and only then — with the mechanism fixed — writes
recovered text through the corrected chain. Text-level cleanup scripts without a fixed chain
simply schedule the next incident.

---

## 3. Diagnostics

- Mojibake pattern-reading: `Ã©`-shapes ⇒ UTF-8 decoded as Latin-1; `â€™` ⇒ UTF-8 decoded as
  Windows-1252; `�` (U+FFFD) ⇒ loss already happened *somewhere* — find where by bisecting hops.
- Hex-dump the boundary in question (response bytes, DB column bytes via `HEX(col)`): bytes tell
  whether corruption is decode-side (bytes correct, display wrong) or storage-side (bytes wrong).
- Check the three declarations independently: HTTP header, `<meta>`, DB connection — they are set
  in three different config files by three different teams, which is the defect rate.

Signature table for the three common shapes:

| You see | Bytes were | Decoded as | Stage |
|---|---|---|---|
| `cafÃ©`, `â‚¹` | Correct UTF-8 | Latin-1 / Windows-1252 | Display-side; recoverable if unsaved |
| `caf�`, `�100` | Anything → U+FFFD written | Lossy decode, then stored | Storage-side; recover from sources only |
| Truncated/ rejected emoji in MySQL | 4-byte UTF-8 | 3-byte `utf8` column | Storage constraint, not display |

---

## 4. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Mojibake in names and currency symbols (canonical) | One hop decodes UTF-8 as Latin-1/1252 | Align declarations per §1; re-decode recovers unsaved text |
| Stored names permanently garbled | Mojibake encoded and saved downstream | Recover from pre-corruption sources/backups; fix the saving hop first |
| Emoji rejected/truncated at insert (MySQL) | Legacy 3-byte `utf8` columns | Migrate to `utf8mb4` (connection + columns) |
| Files break the build/parser on some machines | Source files in mixed local encodings | Repo-wide UTF-8 + editorconfig/CI checks |

---

## 5. Do / Don't

**Do**

- Declare UTF-8 at every hop (§1 table), test with real-world non-ASCII fixtures end to end.

**Don't**

- Transcode “to be safe” through Latin-1; assume the DB connection charset matches table charset.
- Certify encoding with ASCII-only test data.

---

## Sources

- WHATWG Encoding Standard — UTF-8 decode/encode, replacement behaviour
- MDN — *UTF-8*, charset handling; database vendor charset documentation (`utf8mb4`)

---


# WEB.08.02 · Charset declaration order — expanded explanation

## At a glance

A document’s bytes are meaningless until decoded, so the parser must learn the encoding **before**
it decodes body text — hence the declaration has a deadline and a precedence order. Four things:

1. The prescan only reads roughly the **first 1024 bytes**: `<meta charset>` must appear complete
   within that window, effectively first in `<head>`.
2. Precedence: HTTP `Content-Type` charset wins for HTTP-served documents; then BOM; then the
   meta prescan; then heuristics. A wrong-but-earlier declaration beats a right-but-later one.
3. Late or missed declaration ⇒ decode with the wrong encoding, then **re-parse** once discovered —
   bytes already consumed as replacement characters (U+FFFD) in text/attributes/scripts.
4. A UTF-8 BOM in HTML is at best noise and at worst prescan confusion — avoid it in HTML.

---

## 1. What it is: sniffing order and the 1024-byte wall

The encoding-sniffing algorithm (simplified, HTTP case):

1. **Transport layer:** `charset` on the HTTP `Content-Type` header — authoritative when present.
2. **Byte-order mark:** a leading UTF-8 BOM (`EF BB BF`) declares UTF-8 — reliable, but see §2.
3. **Prescan:** the first 1024 bytes are scanned for `<meta charset="…">` (or an `http-equiv`
   pragma equivalent); a tag that *starts* beyond the window, or straddles its end, is invisible.
4. **Fallback:** heuristic/locale defaults — the regime where mojibake (Part A) breeds.

Why the wall exists: the parser cannot wait for the full document before decoding; it speculatively
decodes and streams (web-section-4 Part A). A declaration discovered late forces a **restart with
the corrected encoding**, and content already tokenized (URLs, script identifiers, attribute
values) may have been built from replacement-character decodings. The canonical failure — late
declaration re-parses with replacement characters — is that restart made visible.

The BOM deserves its nuanced line: *inside* UTF-8 text files a BOM is a legitimate signature, and
the sniffing algorithm honours it; but in HTML it commonly appears from Windows editors, survives
into served output, and can collide with templating that treates it as a zero-width character in
text or breaks naive `startsWith('<!DOCTYPE')` checks. Web convention (and the canonical line):
**no BOM in HTML**; declare instead.

---

## 2. Applying it

- **`<meta charset="utf-8">` as the first element in `<head>`** — before `<title>`, comments,
  styles, or any template whitespace/signatures that could push it past byte 1024. In templated
  heads this is a *byte-budget* line: audit rendered output, not the template source (a license
  comment or inline config blob above it is the usual offender).
- **Set the HTTP header too** (`Content-Type: text/html; charset=utf-8`): it outranks meta, covers
  documents whose meta is mangled, and is the only declaration for fragments/CSS contexts that
  lack `<meta>`. Header and meta must *agree* — disagreement resolves to the header, confusing
  everyone who only checked the meta.
- **CSS has its own rule:** external stylesheets take `@charset "UTF-8";` (first bytes, first
  statement) or their HTTP header; inline `<style>` inherits the document encoding.
- **Files on disk:** save templates/sources as UTF-8 *without BOM* (Part A), and let CI grep the
  rendered head’s first 1024 bytes in a smoke test — cheapest possible regression net for exactly
  this concept.

### Worked example: the byte budget, lost and won

Losing head (template source looks innocent; rendered bytes do not):

```html
<!DOCTYPE html><html lang="en"><head>
<!-- generated banner, license block, inline config (600+ bytes) … -->
<title>Shop</title>
<meta charset="utf-8">   <!-- prescan window already spent -->
```

Winning head (declaration is byte zero of `<head>`):

```html
<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>Shop</title>
<!-- everything else -->
```

The bar is not stylistic: prescan stops at byte 1024 of the *document*, so doctype, `<html>`
attributes, whitespace, and template injections all spend from the same budget. Counting in the
template editor misleads; counting rendered bytes (DevTools/CI, §3) is the measurement that counts.
Equivalent pragma form `<meta http-equiv="Content-Type" content="text/html; charset=utf-8">` is
honoured by the prescan too, but the short `charset` form spends fewer bytes — another reason it is
the canonical recommendation.

### Neighbouring declarations, same discipline

- **CSS files:** `@charset "UTF-8";` must be the file’s first bytes (BOM excluded) or rely on the
  HTTP header; a mid-file `@charset` is just an invalid rule the parser drops.
- **JS modules/files:** served `text/javascript` want an explicit UTF-8 charset header or pure
  UTF-8 content with a matching transport declaration; string literals are where a mismatch
  corrupts identifiers and messages silently.
- **XML/SVG documents** carry their own `encoding=` in the prolog — it must agree with the actual
  bytes and transport header, with the same precedence logic as HTML meta.
- **Downloads/`download` filenames and form `accept-charset`:** declare UTF-8 acceptance
  server-side; older-client fallbacks are a compatibility matrix to test, not an assumption.

---

## 3. Diagnostics

- `document.characterSet` in the console reports the encoding that *won* — compare against intent.
- Hex/inspect the first 1024 response bytes (Network → Response, or `curl | head -c 1024`) to see
  what the prescan actually saw, including template-injected prefixes.
- U+FFFD concentration early in the document points here before it points at Part A’s storage hops.
- Bisect by hop: fetch the same URL via origin, CDN, and browser; the first hop whose bytes gain
  a BOM, a banner, or a re-encode is where the declaration stopped travelling intact.
- Recognize the restart signature: correct rendering after a visible reflow/reparse flash, or
  attributes/scripts broken only in non-ASCII content — both say “decoded wrong, then corrected.”

---

## 4. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Late declaration re-parses with replacement characters (canonical) | Meta beyond the 1024-byte prescan window | Meta first in head; verify rendered byte offset |
| Header says UTF-8, meta says something else; meta “fix” does nothing | HTTP charset outranks meta | Align both; debug the header first |
| Mystery zero-width char before doctype/text | UTF-8 BOM from editor/build | Strip BOM in HTML pipeline; declare charset instead |
| Works locally, breaks through one proxy | Proxy re-encodes or injects a banner before meta | Header declaration travels; check per-hop bytes (§3) |

---

## 5. Do / Don't

**Do**

- Charset meta first in `<head>` *and* HTTP header set to UTF-8; smoke-test rendered bytes.

**Don't**

- Bury the declaration under comments/config; ship HTML with a BOM; let header and meta disagree.
- Trust the template’s byte count instead of the rendered document’s first 1024 bytes.
- Assume a locally-correct head survives every proxy/CDN hop unmodified (§3 bisect).

---

## Sources

- WHATWG HTML Standard — encoding sniffing algorithm, prescan (first 1024 bytes)
- WHATWG Encoding Standard — BOM handling

---


# WEB.08.03 · URL encoding — expanded explanation

## At a glance

URLs are a restricted alphabet; arbitrary text (search terms, names, IDs) must be
**percent-encoded** (`%XX` per UTF-8 byte) before it can safely occupy a URL component. Skip it
and structure characters in user data (`/ ? & = #`) stop being data and start being syntax —
broken routes at best, parameter injection at worst. Four things:

1. Build URLs with the **`URL`/`URLSearchParams` APIs** or `encodeURIComponent` per component —
   never string concatenation with raw user text.
2. Encode **per component**: query *values* via `encodeURIComponent`; path *segments* individually
   (the `/` separators themselves stay literal).
3. `encodeURI` is for whole already-structured URIs; it deliberately leaves `?&=#/` intact.
4. Decode exactly once, server-side; double-encoding (`%2520`) and `+`/space asymmetries are the
   everyday integrities.

---

## 1. What it is: reserved characters and the encoder’s contract

The URL grammar reserves characters with structural meaning. User data containing them must be
escaped to UTF-8 bytes as `%XX`:

| Character in data | If unencoded, becomes | Encoded |
|---|---|---|
| `/` in a search term / ID | Path separator → different route/segments (canonical) | `%2F` (single segment still) |
| `&`, `=` in a value | Extra query parameters → **parameter injection** | `%26`, `%3D` |
| `?` | Start of query where path was meant | `%3F` |
| `#` | Fragment start — everything after never reaches the server (web-section Part A §6) | `%23` |
| `+` | In query (`application/x-www-form-urlencoded` decoding): a space | `%2B` (in path segments `+` is literal) |
| Space, non-ASCII | Technically invalid raw; browsers repair inconsistently | `%20`, UTF-8 percent bytes (`é` → `%C3%A9`) |

`encodeURIComponent` escapes everything except `A–Z a–z 0–9 - _ . ! ~ * ' ( )` — i.e. exactly the
query-value contract. `URLSearchParams` applies form encoding (`+` for spaces in query context,
space handling differs from path context): correct for query construction/parsing, wrong tool for
path segments. Power-user nuance: the URL parser *normalizes* dot segments (`..`, `.`) and
re-encodes on serialization — building with `new URL()` gives canonical output for free.

**Choosing the tool, per component:**

| You are building | Use | Why |
|---|---|---|
| Whole URL from parts | `new URL(base)`, then set components | Parser encodes/normalizes each slot correctly |
| Query values | `searchParams.set/append` or `encodeURIComponent` | `& = ? # +` in data become inert |
| One path segment from user data | `encodeURIComponent(segment)` | Keeps `%2F` inside the segment; separators literal |
| Already-structured URI needing only non-ASCII/space repair | `encodeURI` | Leaves structure (`?&=#`) meaningfully intact — never on raw values |

---

## 2. Applying it

- **Construct, don’t concatenate:** `const u = new URL('/search', location.origin);
  u.searchParams.set('q', term);` — encoding, `+`-vs-`%20`, and param separation are handled.
  Legacy string building is allowed only over already-encoded or server-generated safe components.
- **Path parameters are segments:** `'/users/' + encodeURIComponent(id)` keeps a slash-bearing id
  (`a/b`) as one segment (`a%2Fb`); the server must decode the segment *after* routing splits on
  literal `/` — frameworks vary here, so test slash-bearing ids end-to-end, or use opaque IDs that
  avoid the question (base64url/UUID).
- **Decode once, at the boundary:** server frameworks decode query/path components once before app
  code. Decoding twice resurrects `%2526` into a live `&` (injection through the decoder);
  decoding zero times leaks `%XX` into stored/displayed data. Audit custom middleware for extra
  decode passes.
- **Canonicalization caution:** servers/CDNs that normalize `%2F`→`/` before routing (or not)
  decide whether encoded slashes survive — a deployment-pattern difference (cf. web-section-3
  Part H key normalization) to verify, not assume.

### Construction recipes

```js
// Query: build with the URL object; values encode themselves.
const u = new URL("/search", location.origin);
u.searchParams.set("q", term);            // "a&b/c" → q=a%26b%2Fc
u.searchParams.set("page", String(page));
fetch(u);                                  // serialized, canonical

// Path segment: encode the segment, keep the slashes structural.
fetch(`/users/${encodeURIComponent(id)}/orders`);

// Server receives (framework-decoded once): term/id exactly as data.
```

The recipes share one rule: the encoder runs **where the component boundary is known**. Free-form
concatenation (`'?q=' + term`) has no boundary concept, which is why every structural character
in user data becomes syntax there — and why the fix is procedural (use the constructor), not a
denylist of dangerous characters maintained by hand.

### The `+` asymmetry (know which context you are in)

In query strings decoded as `application/x-www-form-urlencoded`, `+` means space and a literal
plus must travel as `%2B`. In path segments, `+` is an ordinary literal character. `URLSearchParams`
implements the query convention automatically — convenient until its output is pasted into a path.
The failure signature is distinctive: values gain/lose spaces or pluses after one hop through a
`searchParams`-built URL reused as a path, or a framework that decodes `+` as space in paths
where it should not. Originating the URL through the correct constructor for its context (§1
table) removes the whole class; string surgery between contexts reintroduces it.

---

## 3. Diagnostics

- Inspect the actual request URL in Network (serialized form) vs. intended data: a raw `/`, `&`,
  or `#` in a value is visible at a glance.
- Server logs showing split routes/extra params for specific inputs (search terms with `/`, `&`)
  name the missing encoder by their content.
- Round-trip test: encode → request → server-side decoded value equality, for `/ ? & = # + %` and
  non-ASCII inputs.
- `%252F` in logs/display = double-encoded somewhere (decoded once too few times); a live `/`
  where a segment was expected = decoded once too many times before routing (§2).
- Compare raw request line (server/proxy logs) against the app’s decoded value: the delta localizes
  whether encoding, transport normalization, or decoding spent the boundary.

---

## 4. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Slash in a search term changes the route (canonical) | Raw concatenation into path | `encodeURIComponent` per segment; `URL` construction |
| `a&admin=true` in a field grants a parameter | Unencoded query value injects params | `searchParams.set`; server-side allowlist params regardless |
| Term truncated at `#` | Fragment truncation in unencoded URL | Encode `#` as `%23` in data components |
| `%2520` displayed / double decode surprises | Encode/decode count mismatch across hops | Decode exactly once at boundary (§2); audit middleware |

---

## 5. Do / Don't

**Do**

- Build URLs via `URL`/`URLSearchParams`; encode each user-controlled component for its context.

**Don't**

- Concatenate raw user text into URLs; decode repeatedly; rely on `encodeURI` for values.

---

## Sources

- WHATWG URL Standard — percent-encoding sets, `URLSearchParams` serialization
- MDN — `encodeURIComponent` vs `encodeURI`, `URL`

---


# WEB.08.04 · Text direction — expanded explanation

## At a glance

Right-to-left (RTL) layouts are **not** mirrored LTR layouts obtained by accident: direction is a
document property (`dir`) that the layout engines (flex/grid/inline flow) obey **only where CSS is
written in logical terms**. Physical left/right CSS pins things to the wrong side under RTL.
Four things worth carrying away:

1. `dir="rtl"` on `<html>` (or a subtree) flips the inline direction for everything inside.
2. **Logical properties** (`margin-inline-start`, `inset-inline-end`, `text-align: start`) flip
   automatically; physical ones (`margin-left`, `left`) never do.
3. Flex row and grid auto-placement follow direction; absolute physical positioning does not.
4. Directional icons need a deliberate mirror-or-not decision; text and logos are never mirrored.

---

## 1. What it is: direction as layout input

`dir` (`ltr` | `rtl` | `auto`) sets the **base direction** of an element’s content: inline flow
runs right-to-left under `rtl`, block progression and flex/grid main axes follow, and text
alignment defaults to the start (right) side. `dir="auto"` infers direction from the first strong
character — right for user-generated content (comments, names, chat) whose language is unknown;
`<bdi>` isolates an embedded opposite-direction run (a Latin name inside an Arabic sentence)
so punctuation reordering doesn’t scramble the surrounding text (the Unicode bidi algorithm is
doing this underneath everything — `dir` is its document-level switch).

CSS has two vocabularies for sides:

| Physical (never flips) | Logical (flips with `dir`) |
|---|---|
| `margin-left/right`, `padding-left/right` | `margin-inline-start/end`, `padding-inline-*` |
| `left`/`right` (positioned) | `inset-inline-start/end` |
| `border-left`, `border-top-left-radius` | `border-inline-start`, `border-start-start-radius` |
| `text-align: left/right` | `text-align: start/end` |

Flex `row` respects direction (main-start becomes right under RTL); `row-reverse` composes on top.
Grid auto-placement likewise follows direction for inline progression. Transforms, absolute
physical offsets, and background positions are yours to flip (or not) explicitly.

### Extended logical vocabulary

| Category | Logical properties |
|---|---|
| Inline spacing | `margin-inline-*`, `padding-inline-*`, `scroll-margin-inline-*` |
| Positioning | `inset-inline-start/end`, `inset-block-start/end` (block axis never flips by `dir`) |
| Borders/radii | `border-inline-start`, `border-start-start-radius`, `border-end-end-radius` |
| Alignment/float | `text-align: start/end`, `float: inline-start/end` |
| Overflow scrollers | `overflow-inline` behaviour follows flow; physical scrollbars handled by UA |

Block-axis properties (`margin-block-start`, `padding-block-end`) also exist for completeness:
they are direction-independent under `dir` alone (they flip under vertical writing modes, a
separate axis) — adopting the logical vocabulary wholesale future-proofs components for both.

---

## 2. Applying it

- **Set direction at the root, scope exceptions locally:** `<html lang="ar" dir="rtl">` for an
  Arabic document; `dir="ltr"` islands for code, numbers-heavy widgets, or embedded LTR content;
  `dir="auto"`/`<bdi>` on user-supplied strings. Language and direction are separate attributes
  (Part E) — most `lang="ar"` pages are RTL, some (fa/ur) likewise, but the *relation* is content,
  not derivation you should compute by hand.
- **Write CSS in logical properties by default** in shared components/design systems: inline
  spacing, padding, text alignment, inset positioning. Physical properties become deliberate
  exceptions (a physical “← back” arrow’s offset, a media progress bar that always grows left→right).
- **Decide icon mirroring per icon:** directional glyphs (back/forward chevrons, send planes,
  reply arrows, disclosure triangles) commonly mirror under RTL — `[dir="rtl"] .icon-back {
  transform: scaleX(-1) }`; non-directional glyphs (search, settings, clocks, logos, media
  play triangles in player conventions) do not. This is a design-system decision table, not a
  per-page guess.
- **Test with real RTL (Arabic/Hebrew) content early:** pseudo-localization tools and
  `dir`-attribute toggling on staging catch pinned-left/right defects that code review misses.
  Numbers/Latin runs inside RTL text exercise the bidi algorithm — check punctuation and
  phone-number/URL rendering specifically.

### Icon mirroring: decide once, in the design system

| Mirror under `dir=rtl` | Never mirror |
|---|---|
| Back/forward chevrons & arrows, reply arrow, send/share directionals, disclosure carets (in nav context), indent/outdent where directional | Logos/wordmarks, search/settings/clock glyphs, media play (player convention), clocks, imagery, text-bearing icons |

Implementation is one rule in the shared icon/component layer —
`[dir="rtl"] .flip-rtl { transform: scaleX(-1) }` — applied per glyph that has been classified,
not sprinkled per page. Media-transport glyphs are the classic false friend: players keep play
pointing right in RTL UIs by convention, while transport *progress* directionality is its own
product decision. Classify deliberately, then encode the classification once.

### Testing routine

1. Toggle `dir` on staging; screenshot key templates in both directions.
2. Fill with Arabic and Hebrew fixtures (names, addresses, numbers, URLs, mixed punctuation).
3. Walk every physical-property usage (`margin-left`, `left`, `float:right`) and justify it
   individually, or convert it (§1 table).

### Forms and controls under RTL

- Icons *inside* inputs (search, clear, calendar) follow the mirror table (§2) — text-entry
  affordances are directional; the typed text itself obeys `dir=auto` on the field.
- Sliders/progress: value grows toward inline-end by convention in most design systems — a
  deliberate `direction`/transform decision per component, documented once, not per page.
- Checkboxes/radios and switch tracks: with logical layout they flip placement automatically;
  custom-drawn controls using physical transforms need the same audit as icons.
- Tables: column order follows direction in grid/flex rebuilds of legacy table layouts; native
  `<table>` column order does **not** flip with `dir` — a known trap when porting LTR table UIs.

---

## 3. Diagnostics

- Toggle `dir` on `<html>` in DevTools for any component: what breaks is physical CSS (table §1).
- Long-content tests with Arabic/Hebrew fixtures (Part A chain) — direction bugs hide behind
  short Latin strings.
- Inspect computed `direction`/`unicode-bidi` where a subtree’s flow surprises.
- Grep the stylesheet for physical properties (`-left`, `-right`, `left:`, `right:`) — each hit is
  either a justified exception or a latent RTL defect, and the grep list *is* the audit list.
- Check bidi-sensitive strings (phone numbers, URLs, mixed-language names) rendered RTL-side:
  trailing punctuation migrating across runs is the `<bdi>`-missing signature (§1).

---

## 4. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Icons and spacing pinned to the wrong side (canonical) | Physical left/right CSS under `dir=rtl` | Logical properties (§1); deliberate icon-mirror table (§2) |
| Mirrored layout skipped text/images alignment | Direction set per-component inconsistently | Root `dir` + scoped islands (§2) |
| Mixed-direction sentence punctuation scrambles | Embedded opposite run without isolation | `<bdi>` / `dir="auto"` on user content |
| “RTL mode” flips logo/text backwards | Mirroring applied to non-directional assets | Mirror only directional icons (§2) |

---

## 5. Do / Don't

**Do**

- Root `dir` from locale, logical CSS by default, `dir="auto"`/`<bdi>` for user content; test Arabic/Hebrew.

**Don't**

- Build layouts from physical sides and “add RTL later”; mirror everything blindly.

---

## Sources

- MDN — `dir`, `<bdi>`, logical properties (`inset-inline-start`, `margin-inline-start`)
- Unicode Standard Annex #9 — Bidirectional Algorithm (underlying model)

---


# WEB.08.05 · Language tags and Intl — expanded explanation

## At a glance

Numbers, dates, currencies, plurals, and lists are **locale-shaped**, and the platform’s
formatting APIs (`Intl.*`) know the shapes — if you tell them the locale explicitly. Hard-coded
`MM/DD/YYYY` and `$`-for-everyone are the canonical failures. Four things:

1. **BCP 47 tags** (`lang="te-IN"`) name language+region(/script) for the document and elements.
2. `Intl.NumberFormat`/`DateTimeFormat`/`RelativeTimeFormat`/`PluralRules` take an **explicit
   locale** — never inherit an ambient default that differs server vs. client.
3. Dates are stored as instants (ISO/UTC) and *displayed* in the user’s locale **and time zone**.
4. Currency needs a code (`currency: 'INR'`), not a symbol you picked.

---

## 1. What it is: tags that name locales, APIs that format in them

**Language tags (BCP 47):** `te` (Telugu), `te-IN` (Telugu as used in India), `zh-Hant-TW`
(script-aware where needed). On `<html lang>` they drive screen readers, hyphenation, font
selection, and translation tooling; on elements they scope correctly-formatted runs inside a
differently-languaged page. `Accept-Language` negotiation (web-section-2 Part E) picks document
language; the tag then *declares* the result to the platform.

**Intl formatters** (construct once per locale+options, reuse):

| API | Formats | Key options |
|---|---|---|
| `Intl.NumberFormat(locale, {style:'currency', currency:'INR'})` | Money, decimals, percent, units | `currency` (ISO code — required for currency style), `numberingSystem` |
| `Intl.DateTimeFormat(locale, {dateStyle, timeZone})` | Dates/times | `timeZone` (IANA name — explicit, never assumed), `calendar`, `numberingSystem` |
| `Intl.RelativeTimeFormat(locale)` | “3 hours ago”, “tomorrow” | `numeric: 'auto'` for word forms |
| `Intl.PluralRules(locale)` | Plural category (`one`/`few`/`many`/…) | Drives grammatically correct count strings per language |
| `Intl.ListFormat(locale)` | “a, b, and c” conjunctions | Locale-correct separators/`and` |

Runtime-default traps: `new Date().toLocaleString()` with no locale uses the *environment’s*
default — the user’s browser in one place, the server’s cannot-be-162-locales Node ICU in
another. Identical data formats two different ways depending on which side renders it. Explicit
locale parameters turn that into a deterministic contract; `Intl.supportedLocalesOf` checks
availability where it matters.

**Tag scoping is surgical:** `lang` on `<html>` sets the document default; `lang` on an element
overrides it for that subtree (quoted foreign text, a user’s name in their own language), which
screen readers and hyphenation honour locally. Script subtags (`zh-Hans`/`zh-Hant`) matter where
language alone underdetermines glyphs. The tag is metadata with behavioural consequences — treat
wrong/missing `lang` as a bug class, not a cosmetic omission, exactly like a wrong `dir` (Part D).

---

## 2. Applying it

- **Pass the locale everywhere, sourced deliberately:** user preference/account locale → `lang`
  attribute → formatter construction. Shared formatter factories keyed by locale (memoized) beat
  ad-hoc `toLocaleString()` sprinkled through components.
- **Instants stored, locals displayed:** persist ISO-8601 UTC instants; render with
  `DateTimeFormat(locale, { timeZone: userZone })`. “Local time” strings stored in the DB are
  unconvertible ambiguities (DST gaps/folds) — a data-model bug masquerading as formatting.
- **Currency = code + amount, always:** `{style:'currency', currency:'INR'}` renders `₹1,234.00`
  in `en-IN` conventions; hard-coded `$` misprices every non-USD user (canonical). Minor-unit
  arithmetic (paise/cents as integers) stays below the formatter.
- **Plurals via `PluralRules`, lists via `ListFormat`:** English’s one/other split is not universal
  (Slavic `few`/`many`, Arabic six categories); selecting message forms by category is the only
  generally correct method. Numbering-system choice (`latn` digits vs. locale-native digits) is an
  explicit product decision per locale, via `numberingSystem` option.
- **Server rendering parity:** SSR formatters must receive the request’s negotiated locale
  explicitly (Part E of web-section-2 negotiation), or server HTML and client hydration format
  differently — a visible mismatch class with the same root as §1’s defaults trap.

### Formatter factory pattern

```js
const cache = new Map();
const fmt = (kind, locale, options) => {
  const key = `${kind}:${locale}:${JSON.stringify(options)}`;
  if (!cache.has(key)) {
    const Ctor = Intl[kind];               // NumberFormat, DateTimeFormat, …
    cache.set(key, new Ctor(locale, options));
  }
  return cache.get(key);
};

fmt("NumberFormat", locale, { style: "currency", currency: "INR" })
  .format(amountMinor / 100);
fmt("DateTimeFormat", locale, { dateStyle: "medium", timeZone: userZone })
  .format(instant);
```

Constructing formatters is comparatively expensive; components format per render. The factory
makes “explicit locale everywhere” the path of least resistance — and the cache key *is* the
audit: every formatting call site declares its locale and options in one readable place.
Companion decisions to make once, in the same module: default numbering system per locale
(native digits vs `latn`), calendar exceptions (`calendar: 'buddhist'` et al. where product
requires), and the resolved-options assertion in tests (§3).

### Pluralization worked pattern

```js
const rules = new Intl.PluralRules(locale);
const category = rules.select(count);      // "one" | "few" | "many" | "other" …
const message = messages[locale][category] ?? messages[locale].other;
```

The pattern generalizes the canonical lesson: English hard-codes a two-form world
(`1 item` / `n items`) that a large share of locales do not inhabit. `PluralRules.select` returns
the locale’s own category for the count; the message table supplies the correctly inflected
string per category, with `other` as the universal fallback. The same case-driven approach —
category first, string second — is how `RelativeTimeFormat`’s word forms (`numeric:'auto'`
for “tomorrow/yesterday”) stay correct without hand-rolled date arithmetic.

---

## 3. Diagnostics

- Console-check `Intl.DateTimeFormat().resolvedOptions()` (and siblings): the resolved locale,
  calendar, numbering system, and time zone name every implicit default in play.
- Render the same fixture data under `te-IN`, `ar-EG` (RTL digits), `de-DE` (decimal comma) —
  formatting bugs announce themselves across that trio faster than in code review.
- Fallback audit: features missing in a runtime (small-ICU Node) degrade to `en-US` silently —
  verify full-ICU on the server runtime.
- Grep for locale-free formatting calls (`toLocaleString()`, `toLocaleDateString()` with no
  arguments): each hit is an ambient-default dependency (§1) with server/client divergence risk.
- Assert `resolvedOptions().locale` in contract tests for SSR routes: negotiation (web-section-2
  Part E) must survive into the rendered tag and the formatters identically.

---

## 4. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Hard-coded `MM/DD/YYYY` and `$` for every user (canonical) | Format strings/symbols baked in | `Intl` with explicit locale + currency code (§2) |
| Server-rendered dates shift on hydration | Ambient default locale differs server vs client | Explicit locale from negotiated preference on both sides |
| “Tomorrow” is yesterday in another timezone | Local-time strings stored/rendered without zone | Store instants (UTC ISO); format with explicit `timeZone` |
| Wrong plural grammar in fetched languages | English one/other logic generalized | `PluralRules` category-driven messages |

---

## 5. Do / Don't

**Do**

- Tag documents/elements (`lang`), pass explicit locales to Intl, store instants, format with codes/zones.

**Don't**

- Rely on runtime-default locales; bake currency symbols or date patterns into strings.

---

## Sources

- ECMA-402 — ECMAScript Internationalization API (`Intl.*`)
- MDN — `Intl.NumberFormat`, `Intl.DateTimeFormat`, language tags (BCP 47)
- IANA — time-zone database (zone names for `timeZone`)

---
