# WEB.03 · Headers, cookies, caching primitives — expanded explanations


---

# WEB.03.01 · Header categories — expanded explanation

## At a glance

A header is a named field on a request or response. **Which category a header belongs to decides
who may set it, who may read it, and whether intermediaries forward it** — that is why this is the
gateway concept for all of §3. Four things worth carrying away:

1. **Request** headers describe what the client wants; **response** headers describe what the
   server decided; **representation** headers describe the body being carried.
2. **Connection (hop-by-hop) headers** die at the first proxy and must never carry application data.
3. Custom data travels in `X-` or vendor headers — small, named, and (cross-origin) explicitly
   exposed, or JavaScript will never see it.
4. Many headers are **forbidden to script**: the browser silently refuses them, which looks exactly
   like "the API is broken" until you know the rule.

---

## 1. What it is: the four categories

| Category | Direction | Examples | Job |
|---|---|---|---|
| Request | client → server | `Accept`, `Accept-Language`, `Authorization`, `Cookie`, `Origin`, `Host` | state what is wanted or offered |
| Response | server → client | `Set-Cookie`, `Location`, `Cache-Control`, `WWW-Authenticate`, `Access-Control-*` | state what was decided or required |
| Representation | describes the body | `Content-Type`, `Content-Encoding`, `Content-Language`, `Content-Length`, `Content-Range` | say what the bytes in this message *are* |
| Connection | hop-by-hop only | `Connection`, `Keep-Alive`, `TE`, `Trailer` | negotiate the current link between two neighbours; never forwarded |

Two properties follow from the table:

- **Representation headers belong to the selected representation** (Part B, `WEB.02.05`). The same
  URL serving HTML and JSON carries different `Content-Type`/`Content-Language` on each reply.
- **A header named in `Connection:` is hop-by-hop by declaration** — proxies strip it and
  everything it lists. Application data hidden there vanishes at the first CDN or load balancer.

**Custom headers.** `X-Request-Id`, `X-Correlation-Id`, `X-RateLimit-*` and vendor-prefixed names
(`X-Api-Version`) are the accepted vehicle for app metadata. Keep them few, small, and documented;
anything user-specific belongs in a body or a cookie, not a header sprayed on every request.

---

## 2. Who may set and read what (the part that bites)

**Forbidden request headers (script cannot set).** `Host`, `Content-Length`, `Cookie`, `Origin`,
`Connection`, `Transfer-Encoding` and kin are browser-controlled. `fetch` with
`headers: { Host: "svc.internal" }` is silently ignored — a security feature, not a bug.

**Forbidden response headers (script cannot read).** `Set-Cookie` is not readable via
`Response.headers.get()` (`getSetCookie()` exists for the few legitimate cases). Concluding
"login set no cookie" from a null read is the canonical false alarm.

**CORS exposure.** Cross-origin, JavaScript may read only the CORS-safelisted response headers
(`Cache-Control`, `Content-Language`, `Content-Length`, `Content-Type`, `Expires`,
`Last-Modified`, `Pragma`) unless the server lists more in `Access-Control-Expose-Headers`. A
correct `X-RateLimit-Remaining: 41` on the wire still reads as `null` in `fetch` until exposed
(`WEB.06.03`).

**Application of the model.** Before debugging a missing header, classify it: is it forbidden,
unexposed, or genuinely absent? `curl -i` shows the wire truth; DevTools shows what script was
allowed to see. Most "broken API" header reports are category errors, not server faults.

---

## 3. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Custom response header is `null` in JS but present in `curl` | Not in `Access-Control-Expose-Headers` (cross-origin safelist) | Expose it explicitly, or read it server-side |
| "Server never sets the session cookie" | Reading forbidden `Set-Cookie` via `headers.get()` | Check DevTools Application panel / `getSetCookie()` |
| Header set in `fetch` has no effect | Forbidden request header, silently dropped | Use a mechanism the platform allows (real host, real cookie jar) |
| App metadata disappears behind the CDN | Carried in a hop-by-hop / `Connection`-listed header | Move it to an end-to-end custom header (§1) |
| Auth works in Postman, fails in browser | `Authorization` present but `Cookie` jar differs; categories confused | Compare full request headers in DevTools, not just bodies |

---

## 4. Do / Don't

**Do**

- Classify every header you add: request, response, representation, or custom — and who reads it.
- Expose every custom response header JS needs via `Access-Control-Expose-Headers`.
- Keep `X-Request-Id` end-to-end for log correlation (`WEB.02.09` error contract).

**Don't**

- Read forbidden headers in `fetch` and conclude the API is broken.
- Put application data in hop-by-hop headers or in headers a proxy may strip.
- Invent a new header per endpoint; one documented convention beats twenty ad-hoc names.

---

## Sources

- RFC 9110 — HTTP Semantics, §5 (fields), §6.6/§7.1 (representation metadata, hop-by-hop fields)
- MDN — *HTTP headers*, *Forbidden request headers*, *CORS simple requests / exposed headers*

---


# WEB.03.02 · Cache-Control directives — expanded explanation

## At a glance

`Cache-Control` is the response header that tells every cache — browser, proxy, CDN — whether it
may store this reply, for how long, and what it must do when the copy ages. **It is the single
biggest lever on repeat visits:** correct values turn repeat loads into zero-network cache hits,
wrong values either leak stale or private data or throw all that benefit away. Five things:

1. `max-age` = freshness lifetime (seconds). `s-maxage` = the same, for shared (CDN) caches only.
2. `no-cache` ≠ "never store": store allowed, **revalidate before every use**.
3. `no-store` = never store anywhere. Reserved-uniformly applied, it kills even hashed assets.
4. `immutable` = content under this URL will not change in the freshness window; skip revalidation.
5. `stale-while-revalidate` = serve stale briefly while refreshing in the background.

---

## 1. The directive table

| Directive | Meaning |
|---|---|
| `max-age=N` | Fresh for N seconds (all caches) |
| `s-maxage=N` | Fresh for N seconds in **shared** caches; overrides `max-age` there; implies `proxy-revalidate` |
| `no-cache` | May store, must **revalidate** with origin/CDN before serving |
| `no-store` | Must not store any part, anywhere, at any time |
| `private` | Browser cache only; shared caches must not store |
| `public` | Shared caches may store (caution: even responses to authorized requests) |
| `immutable` | Within max-age the representation will not change — reload need not revalidate |
| `must-revalidate` | Once stale, must revalidate; serving stale is not allowed |
| `proxy-revalidate` | `must-revalidate`, for shared caches only |
| `stale-while-revalidate=N` | Serve stale up to N s while one background revalidation runs |
| `stale-if-error=N` | Serve stale up to N s if origin errors |
| `no-transform` | Intermediaries must not alter the payload (e.g. recompress) |

`Cache-Control` overrides legacy `Expires`/`Pragma` when both are present. Absent explicit
directives, caches fall back to heuristic freshness from `Last-Modified` — unpredictable; always
state intent explicitly.

---

## 2. Applying it: three recipes cover most of the web

**Hashed static assets** (`/static/app.a3f9c1.js` — new content gets a new URL):
`Cache-Control: public, max-age=31536000, immutable`. One year, zero revalidation, zero staleness
risk — the URL itself is the version (Part C, `WEB.03.03`).

**HTML documents and shells:** freshness is a deployment decision. Long-lived HTML is how stale
deploys get stuck in browsers, so: `max-age=0, must-revalidate` with a strong `ETag` (Part C), or
at a CDN `s-maxage=60, stale-while-revalidate=300` so edge copies refresh without blocking users.

**Private or sensitive responses:** `Cache-Control: private, no-cache` for data that may be cached
only by this user's browser after revalidation, `no-store` when even that is too much (the response
must not touch disk history, shared machines, or intermediary logs).

The recurring disaster in the canonical line is **`no-store` sprayed across hashed assets** by a
blanket security policy: every repeat visit re-downloads megabytes that could have been immutable
for a year. Scope strictness to the responses that need it.

---

## 3. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Repeat visits re-download everything | `no-store` (or `max-age=0` + no validators) on cacheable assets | Recipe per class (§2); hashed assets get `immutable` |
| Users stuck on yesterday's deploy for days | Long `max-age` on HTML documents | Short/zero `max-age` on HTML; version the assets it references |
| Private/account data served from CDN to another user | `public` or missing `private` on authorized response | `private` (or `no-store`) on authenticated responses |
| `no-cache` "didn't stop caching," considered a bug | It permits storing; it mandates revalidation | That is correct behaviour — use `no-store` only if storage itself is forbidden |
| CDN ignores browser `max-age` | Shared cache honours `s-maxage` when present | Set both deliberately; know which cache you are tuning |

---

## 4. Do / Don't

**Do**

- Decide freshness per resource class: hashed asset, document, API data, sensitive response.
- Pair long freshness with content-addressed URLs (`immutable`) or validators (Part C).
- Use `stale-while-revalidate` at the edge for HTML to hide origin latency.

**Don't**

- `no-store` on hashed assets — it kills all caching for content that can never go stale.
- Long `max-age` on any URL whose content changes in place.
- `public` on responses to authorized requests unless sharing is genuinely safe.

---

## Sources

- RFC 9111 — HTTP Caching, §5 (`Cache-Control` directives, stored responses, freshness)
- MDN — *Cache-Control*, *HTTP caching*

---


# WEB.03.03 · Validators — expanded explanation

## At a glance

A validator is a stamp on a representation that lets a cache ask "has this changed?" instead of
downloading it again. Two kinds exist: **`ETag`** (a version identifier) and **`Last-Modified`**
(a timestamp). Together they enable the conditional request and its cheap **304 Not Modified**
answer (web-section-2 Part F, `WEB.02.06`). Three things worth carrying away:

1. **Strong ETag** (`"abc123"`) means *byte-for-byte identical* — usable for ranges and write
   preconditions. **Weak ETag** (`W/"abc"`) means *semantically equivalent* — fine for display.
2. When both validators are sent, the cache compares the **ETag first** (`If-None-Match` wins).
3. The invariant is absolute: **content changes ⇒ ETag changes.** A stable ETag on changed content
   serves stale UI indefinitely.

---

## 1. What it is: ETag strength

| Form | Promise | Safe uses |
|---|---|---|
| `"v123-ab12"` (strong) | The representation data is identical, byte for byte | Conditional GET, `If-Match` write preconditions, range requests (`WEB.02.07`) |
| `W/"v123-ab12"` (weak) | Semantically equivalent; trivial differences (whitespace, timestamps, ordering) may exist | Conditional GET for display; **not** `If-Match`, not ranges |

Generation rule: derive the strong ETag from the **content itself** (a hash of the bytes) or from
a **version counter that increments on every change** (database `version`/`updated_at` pair).
A hash of the URL, a deploy timestamp shared by all files, or a per-request random value all break
the invariant in opposite directions: never-change and always-change.

`Last-Modified` is a GMT timestamp with **one-second granularity**. Two changes inside one second
look identical, and clock skew between origin and CDN can invert comparisons. Send it as a useful
secondary signal and for heuristic freshness (Part B), never as the only validator for fast-moving
content.

---

## 2. How it is used

```
Request:   GET /app.js        If-None-Match: "a3f9c1"
Response:  304 Not Modified   ETag: "a3f9c1"        (no body — reuse stored copy)
           — or —
Response:  200 OK             ETag: "b71d02"        (full new body)
```

For writes, the same stamp becomes a precondition: `If-Match: "a3f9c1"` means "apply only if the
resource is still this version," and a mismatch answers **412 Precondition Failed** instead of
silently overwriting a newer edit (collaborative-editing protection, web-section-2 Part F §3).

**Application of the model.** Pair validators with `Cache-Control` deliberately: `max-age=0` plus
a stable strong ETag costs one cheap conditional round trip per revisit and zero body bytes when
nothing changed — the right shape for HTML shells and polling JSON alike. For hashed assets the
URL is the version and validators become unnecessary (Part B recipe).

---

## 3. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Stale UI served forever after deploy | Content changed, ETag did not (URL hash, frozen timestamp) | ETag = content hash or monotonic version; bump on change |
| ETag changes every request; 304 never happens | Random/timestamp-per-request ETag generation | Derive from content or stored version (§1) |
| Missed fast updates look "cached wrong" | `Last-Modified` second granularity / clock skew | Prefer ETag; treat timestamp as secondary |
| Range request corrupts a resumed download | Weak ETag used where strong comparison is required | Strong ETags only for ranges and `If-Match` |
| Two editors overwrite each other | Writes sent without `If-Match` precondition | Send the read ETag on update; handle 412 by reloading |

---

## 4. Do / Don't

**Do**

- Generate strong ETags from content hash or version counter; update them atomically with content.
- Send `ETag` and `Last-Modified` together; let `If-None-Match` take precedence.
- Use `If-Match` on conflicting writes and surface 412 as "reload and retry."

**Don't**

- Change content while keeping a stable ETag — the canonical stale-UI failure.
- Use weak ETags for byte-exact operations (ranges, `If-Match`).
- Rely on `Last-Modified` alone for anything changing faster than once a second.

---

## Sources

- RFC 9110 — HTTP Semantics, §8.8 (ETag, strong/weak comparison), §13 (conditionals)
- RFC 9111 — HTTP Caching, §4 (validating stored responses)
- MDN — *ETag*, *If-None-Match*, *304 Not Modified*

---


# WEB.03.04 · Vary — expanded explanation

## At a glance

`Vary` tells caches: **"the stored reply for this URL depends on these request headers — keep one
copy per combination."** Without it, a shared cache can serve one visitor's variant to everyone:
mobile HTML to desktops, English to Telugu readers, gzip bytes to a client that asked for identity.
Three things worth carrying away:

1. `Vary` names the **secondary cache key** — URL plus the listed headers (Part H builds on this).
2. Every added header **multiplies stored variants**; high-cardinality headers destroy hit rate.
3. `Vary: *` means "always revalidate" — effectively uncacheable at a CDN. Avoid it on hot content.

---

## 1. What it is

```
Vary: Accept-Encoding, Accept-Language
```

means the cache key is really `(URL, Accept-Encoding, Accept-Language)`. A request whose listed
headers differ from every stored entry is a miss (fetch, then store under its own combination);
a matching request is a hit. Headers **not** listed do not separate copies — if the response
actually depended on one, the cache will happily serve the wrong variant, which is the
"one variant poisoning the cache" failure.

Typical legitimate uses: `Accept-Encoding` (compressed vs identity bytes), `Accept-Language`
(localized documents, `WEB.02.05`), `Origin` / `Access-Control-Request-*` (CORS responses must
not be served to the wrong origin), and — reluctantly — a **bucketed** device class.

---

## 2. Applying it: keep cardinality under control

- **Vary on meaning, not on identity.** `Accept-Language: en-US,en;q=0.9` has thousands of
  spellings for the same intent. Prefer normalizing at the edge to a small set of language
  buckets, or put language in the URL (`/te/`, `/en/`) where the key is exact.
- **Never `Vary: Cookie`, never raw `User-Agent`.** Per-user cookies and per-browser UA strings
  make every entry unique: hit rate collapses to zero and personalized bodies risk leaking
  across users. If content differs by device, bucket it (mobile/desktop/tablet, Part H) or split
  by hostname.
- **Be consistent.** If the origin sometimes varies on a header and sometimes does not, caches
  mix entries unpredictably. Emit the same `Vary` for the same resource every time, including on
  error responses that get cached.
- **`Vary: *` is a kill switch, not a fix.** It forces revalidation of every stored copy. Reserve
  it for genuinely uncacheable-by-design responses and prefer `Cache-Control` (Part B) to say so.

---

## 3. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Mobile HTML served to desktop (canonical) | Variant selected by UA/device, no `Vary` | `Vary` on the device signal — bucketed — or separate host |
| Compressed bytes served to a client that cannot decode them | `Accept-Encoding` not in `Vary` | `Vary: Accept-Encoding` (usually handled by CDN defaults — verify) |
| Wrong language after first visitor warms the cache | Localized body cached under URL-only key | `Vary: Accept-Language` with normalized buckets, or language in URL |
| CDN hit rate near zero despite `Vary` present | `Vary: *`, `Vary: Cookie`, or raw UA in the list | Remove high-cardinality fields; bucket or split the resource |
| CORS failure only sometimes, only via CDN | Variant cached without `Origin` in `Vary` | `Vary: Origin, Access-Control-Request-Headers` on CORS responses |

---

## 4. Do / Don't

**Do**

- `Vary` on every request header the representation genuinely depends on.
- Normalize high-cardinality signals into a few buckets at the edge before they reach the key.
- Keep the `Vary` list identical for a resource across deploys and error paths.

**Don't**

- `Vary: *` on CDN content — it disables the cache you paid for.
- `Vary: Cookie` or raw `User-Agent` — fragmentation plus leak risk.
- Rely on `Vary` to fix a response that should simply never be shared (use `private`/`no-store`, Part B).

---

## Sources

- RFC 9111 — HTTP Caching, §4.1 (constructing cache keys, `Vary` processing), §5.5 (`Vary: *`)
- MDN — *Vary*

---


# WEB.03.05 · Cookie attributes — expanded explanation

## At a glance

A cookie's **attributes** decide where it is sent, who can read it, and how long it lives — for a
session cookie, that is the entire security and scope story. The safe default recipe is:

```
Set-Cookie: session=…; Path=/; Secure; HttpOnly; SameSite=Lax; Max-Age=…
```

Five things worth carrying away:

1. **`Secure`** — send only over HTTPS (localhost excepted).
2. **`HttpOnly`** — JavaScript cannot read the value; an XSS payload can still *use* the session
   but cannot steal the token itself.
3. **`SameSite`** — controls cross-site sending: `Lax` default, `Strict` for sensitive, `None`
   (requires `Secure`) only for genuine cross-site embedding.
4. **`Path=/` explicit, `Domain` minimal or absent** — scope is a security boundary, not a hint.
5. Modern browsers **default unspecified `SameSite` to `Lax`** and reject `SameSite=None`
   without `Secure`.

---

## 1. The attributes, precisely

| Attribute | Effect |
|---|---|
| `Secure` | HTTPS-only transport; also required for `SameSite=None` and the `__Host-` prefix |
| `HttpOnly` | `document.cookie` cannot read it (the browser still sends it on requests) |
| `SameSite=Lax` | Sent on same-site requests and cross-site **top-level GET** navigations; withheld on cross-site POST/subresource |
| `SameSite=Strict` | Never sent cross-site — not even when arriving via an external link |
| `SameSite=None` | Sent cross-site; **must** pair with `Secure`; for embedded/SSO contexts only |
| `Path=/` | Sent to all paths at/under it; defaults (current directory) are a classic scope bug — set explicitly |
| `Domain=example.com` | Sent to that domain **and all subdomains**; omit it for host-only cookies on `app.example.com` |
| `Max-Age` / `Expires` | Persistence; absent = session cookie, dies with the browser session |
| `__Host-` prefix | Contract: `Secure` + `Path=/` + no `Domain` — browsers reject non-conforming cookies |
| `Partitioned` | Opts a cross-site cookie into partitioned (per-site) storage — the modern path for embedded third-party contexts |

---

## 2. Applying it: defaults and their reasons

**Default session recipe:** `Secure; HttpOnly; SameSite=Lax; Path=/`, no `Domain` (host-only),
short-enough `Max-Age` matching session policy. This is the canonical line's recommendation and it
should be the framework default every application starts from.

**When `Strict`:** high-value state-changing sessions where arriving from an external link should
feel logged-out until a same-site navigation occurs. Known cost: OAuth/SSO callbacks arrive
cross-site — a `Strict` session cookie is withheld on the return redirect and the flow can loop
(the `WEB.01.06` redirect-loop family). Compensate in the callback design, or keep `Lax` there.

**When `None`:** only genuine cross-site embeds (payment iframe, embedded widget). It reopens the
CSRF surface `Lax`/`Strict` exist to close, so pair it with CSRF tokens on unsafe methods and keep
the embedded cookie's privileges minimal.

**Scope discipline.** Broad `Domain=.example.com` lets any compromised or careless subdomain set
and read cookies for the whole family; `Path` narrower than `/` silently withholds the cookie
from sibling paths (auth works on `/api`, breaks on `/app`). Minimal domain, explicit path.

---

## 3. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Session token readable by injected script (canonical XSS theft) | `HttpOnly` absent | `HttpOnly` on every credential cookie (Part G) |
| Login "works" on some pages only | `Path` scoping mismatch or default-path surprise | Explicit `Path=/` for session; set the same path when deleting |
| User logged out when arriving from email/external link | `SameSite=Strict` withheld on cross-site top-level GET | `Lax` for general sessions; `Strict` only where that UX is intended |
| Cookie silently rejected by browser | `SameSite=None` without `Secure` | Add `Secure` — or reconsider whether `None` is needed at all |
| Subdomain can overwrite the app's session cookie | Broad `Domain` shared across subdomains | Host-only cookies (omit `Domain`); `__Host-` prefix for the strongest contract |

---

## 4. Do / Don't

**Do**

- Ship `Secure; HttpOnly; SameSite=Lax; Path=/` as the default for session cookies.
- Omit `Domain` (host-only) unless cross-subdomain scope is a deliberate requirement.
- Use `__Host-` for primary session cookies where the framework supports it.

**Don't**

- Issue credential cookies without `HttpOnly` — theft surface is total (Part G).
- Reach for `SameSite=None` to make an embed work before exhausting same-site designs.
- Share one broad `Domain` across mutually distrusting subdomains.

---

## Sources

- RFC 6265bis — Cookies: `SameSite`, prefixes, storage limits (browser-implemented)
- MDN — *Set-Cookie*, *SameSite*, *HttpOnly*
- OWASP — *Session Management Cheat Sheet* (attribute defaults, rotation)

---


# WEB.03.06 · Cookie limits — expanded explanation

## At a glance

Browsers enforce cookie limits **silently**: a cookie that exceeds the size budget, or a domain
that exceeds the count budget, is dropped or truncated with no error anywhere — and the visible
symptom is inexplicably broken auth. Budget conservatively and the problem never appears:

1. **≤ ~4 KB per cookie** (name + value + attributes) — plan to a few hundred bytes.
2. **~50 cookies per domain** as the safe planning budget; exact caps vary by browser, and excess
   cookies evict older ones without notice.
3. Every matching cookie is **sent on every request** — cookie weight is request weight, paid on
   every navigation, API call, and asset fetch under that `Path`.
4. Oversized header blocks can trip server/proxy limits (**431 Request Header Fields Too Large**).

---

## 1. What the limits actually are

The numbers above are **implementation budgets, not protocol guarantees** — they descend from
RFC 6265-era guidance (4 KB per cookie, 50 per registrable domain) and browsers still vary around
them. Treat them as the safe design envelope:

| Budget | Planning value | Why it bites |
|---|---|---|
| Per-cookie size | ≤ 4 KB total; aim ≤ ~512 B for session data | Larger cookies are truncated/dropped; base64 JWTs inflate ~33% |
| Cookies per domain | ~50 | Excess evicts least-recently-used cookies — often the session, mid-flow |
| Total header size | Keep `Cookie:` well under a few KB | Proxies/servers reject oversized headers (431); every request pays the bytes |

**Application of the model.** Store a **reference**, not the payload: a session cookie carrying an
opaque ~128-byte session ID (resolved server-side) fits every budget with room to spare. A JWT
carrying the whole profile — roles, preferences, avatar URL — spends the budget, is resent on
every request, and still has to be parsed by everything downstream.

---

## 2. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Auth intermittently logs users out, no server error | Session cookie evicted (count budget) or truncated (size) | Audit cookie count/size in DevTools; shrink to a session ID |
| JWT split across cookies reassembles wrongly (canonical) | Oversized token chunked; one chunk evicted/expired, reassembly corrupt | Do not chunk tokens; move claims server-side, cookie carries only the ID |
| Random 431s in production, fine locally | Accumulated cookies + headers exceed a proxy limit | Budget total `Cookie:` size; scope `Path` narrowly so not all cookies ride every request |
| Third-party/analytics cookies crowd out the session | Count spent on non-essential cookies per domain | Consolidate prefs into one cookie; delete stale ones (`Max-Age=0`, matching `Path`/`Domain`) |

Two cheap disciplines prevent most of this: **consolidate** (one prefs cookie, not twelve) and
**scope by `Path`** (an `/api` auth cookie does not ride along on every static asset request —
and vice versa). When deleting, the `Set-Cookie` that expires must carry the **same** `Path` and
`Domain` as the original, or the browser keeps a second, shadow cookie.

---

## 3. Diagnostics

- DevTools → Application → Cookies: count, sizes, and which cookies match a failing request.
- Network panel: inspect the actual `Cookie:` header length on a representative request.
- Reproduce cross-browser: limits and eviction differ, so "works in Chrome" proves little here.

---

## 4. Do / Don't

**Do**

- Carry an opaque session identifier; resolve the payload server-side.
- Budget: small per-cookie size, conservative count, narrow `Path` scope.
- Expire cookies deliberately with matching scope attributes.

**Don't**

- Split a large JWT across cookies and reassemble it client- or server-side from chunks.
- Let marketing/analytics tags spend the domain's cookie budget beside the session.
- Assume a dropped oversized cookie will log anything — it will not; that silence is the bug.

---

## Sources

- RFC 6265 — HTTP State Management Mechanism, §6.1/§6.3 (size recommendations, eviction)
- MDN — *Cookies*, §"Cookie limits"

---


# WEB.03.07 · JS-visible vs server-only state — expanded explanation

## At a glance

Where state lives decides **who can read it**, and who can read it decides how badly an XSS or a
compromised third-party script hurts. The rule is one line:

> **Secrets live server-only (`HttpOnly` cookies, server sessions). JavaScript-visible storage
> (`localStorage`, `sessionStorage`, IndexedDB) holds only cosmetic, non-sensitive preferences.**

Five things worth carrying away:

1. Any script running in the page — yours, injected, or a compromised tag — can read
   JS-visible storage. That is the whole threat model for localStorage tokens.
2. `HttpOnly` stops **theft-by-reading**; it does not stop a script from *using* an authenticated
   browser session. CSRF protections still matter.
3. Auth state shown in the UI is a hint derived from the server (`/me`), never a stored credential.
4. The strongest form is the **BFF pattern**: tokens never reach the browser at all.
5. Cosmetic prefs (theme, language, last-used filter) are legitimate localStorage residents.

---

## 1. The storage map

| Store | JS-readable? | Persists? | Sent automatically? | Fit for |
|---|---|---|---|---|
| `HttpOnly` cookie | **No** | per `Max-Age` | Yes, scoped by `Path`/`Domain`/`SameSite` | Session IDs, refresh tokens |
| Plain cookie | Yes (`document.cookie`) | per `Max-Age` | Yes | Non-secret flags only |
| `localStorage` | Yes | Until cleared | No — must attach manually | Theme, locale, UI prefs |
| `sessionStorage` | Yes | Tab session | No | Ephemeral UI state |
| In-memory (JS variable) | Yes, while page lives | No | No | Short-lived access tokens (reload = re-auth) |
| Server session / BFF | No — never leaves the server | Server-side | Via `HttpOnly` cookie only | Access + refresh tokens (BFF) |

Note the asymmetry: cookies are sent automatically (hence CSRF exposure, mitigated by
`SameSite` + tokens), while storage APIs must be attached manually (hence no ambient CSRF, but
total readability by any script in the origin).

---

## 2. The canonical failure, and the architectures that avoid it

**Failure:** refresh token in `localStorage`. One injected script — a supply-chain hit on a
third-party tag, a stored-XSS hole, a malicious extension of the page's trust — reads the token
and exfiltrates it. The attacker now owns a long-lived credential that survives password-adjacent
fixes until explicitly revoked. `HttpOnly` exists precisely to make this read impossible.

**Standard fixes, in increasing strength:**

- **HttpOnly cookie session:** the browser holds only an opaque session ID; JS can neither read
  nor attach it. XSS can still ride the session's authority for its lifetime — keep sessions
  scoped, short, and CSRF-protected.
- **Short-lived access token in memory + rotating refresh token in an `HttpOnly`, `Secure`,
  `SameSite` cookie:** a reload re-exchanges the refresh token; a stolen access token expires in
  minutes; refresh rotation detects replay.
- **BFF (backend-for-frontend):** a server-side component holds access/refresh tokens; the browser
  holds only the BFF's own `HttpOnly` session cookie. Tokens never enter JS-reachable space at all.

**Application of the model.** Audit storage by question, not by habit: "if every script on this
page were hostile tomorrow, what could it take?" Anything whose loss matters answers the storage
decision for you. `localStorage` keys named `token`, `auth`, `jwt`, or `refresh` are findings,
not conveniences.

---

## 3. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Refresh token exfiltrated by one injected script (canonical) | Long-lived credential in JS-visible storage | `HttpOnly` cookie (or BFF); rotate on use |
| Account takeover persists after "logout" in one tab | Token copied to localStorage outlives the session | Server-side revocation on logout; tokens never in storage |
| Third-party tag reads user identifiers | PII/IDs placed in localStorage for analytics convenience | Keep PII server-side; send only coarse, non-sensitive signals |
| UI shows logged-in after session truly expired | Auth inferred from a stored flag instead of server truth | Derive UI auth from `/me`; on 401 clear hints and re-auth (`WEB.02.04`) |

---

## 4. Do / Don't

**Do**

- Secrets in `HttpOnly` cookies or server-side (BFF); short-lived access tokens in memory at most.
- Cosmetic prefs in localStorage; derive auth UI state from a server endpoint.
- Rotate refresh tokens and revoke server-side on logout/compromise.

**Don't**

- Store access or refresh tokens in localStorage/sessionStorage/IndexedDB — ever.
- Treat `HttpOnly` as XSS-proof: it blocks theft, not misuse of the live session.
- Ship auth decisions based on client-stored flags the server does not verify.

---

## Sources

- OWASP — *HTML5 Security Cheat Sheet*, *Session Management Cheat Sheet*, *Cheat Sheet Series: Authentication*
- MDN — *HttpOnly*, *localStorage*, *Cookie*
- RFC 6265bis — cookie attributes and prefixes (browser-implemented)

---


# WEB.03.08 · CDN cache keys — expanded explanation

## At a glance

A CDN cache key is the lookup string that decides whether a request **hits** a stored copy or
**misses** to origin. Hit rate is money and latency at once: every miss is an origin fetch the
edge exists to prevent. The craft is choosing exactly the inputs that change the response —
no more (fragmentation), no fewer (wrong-variant poisoning, Part D).

1. Default key ≈ scheme + host + path + query string. Every distinct query spelling is a
   distinct entry until you normalize it.
2. **Strip tracking parameters** (`utm_*`, `fbclid`, `gclid`, …) — same content, endless keys.
3. **Normalize order and encoding** of the parameters that remain.
4. Keep **meaningful** parameters (page, language, currency, variant) and bucketed device class
   in the key; keep cookies and session identifiers out of it entirely.

---

## 1. What the key is made of

| Ingredient | In the key? | Notes |
|---|---|---|
| Path (normalized trailing slash/case/encoding) | Yes | `/docs` vs `/docs/` are different entries until normalized |
| Meaningful query params (`page`, `lang`, `currency`) | Yes, order-normalized | `?a=1&b=2` ≡ `?b=2&a=1` after sorting |
| Tracking/spurious params (`utm_source`, `fbclid`, `ref`) | **Strip** | The canonical fragmentation failure (below) |
| Device class (mobile/desktop bucket) | Only if content truly differs | 2–3 buckets maximum (Part D) |
| `Accept-Language` / geo / currency | Bucketed, or in URL | Raw header values fragment; buckets don't |
| Cookies, `Authorization`, session IDs | **Never** | Per-user keys = zero sharing + leak risk (Part D) |
| Version query on hashed files (`?v=…`) | Only if the filename is not already hashed | Prefer hashed filenames; then ignore the query |

`Vary` (Part D) is the origin-declared half of this same mechanism: the origin names header-based
ingredients, the CDN's key rules name URL-based ones. Both halves must be deliberate.

---

## 2. The canonical failure: `utm_source` fragmentation

A campaign link arrives as `/pricing?utm_source=newsletter`. The page itself is identical for
every visitor, but the default key now includes `utm_source=newsletter` — and next week a
different campaign, a different value, a different entry, a **miss**. Multiply by every tracking
parameter, every A/B bucket tag, every stray `?v=timestamp`: the cache fills with one-entry
variants, hit rate approaches zero, and the CDN silently becomes an expensive pass-through to
origin. Nothing is wrong with any single response; the key was simply never designed.

**Application of the model.** Maintain an explicit allowlist: path + sorted meaningful params +
(bucketed device/language where content differs). Strip known tracking parameters at the edge
before keying, normalize query order and encoding, and leave cookies and auth out — personalized
responses belong at origin or behind `private` handling (Part B), not in a shared key.

---

## 3. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| `?utm_source=` fragments cache into near-zero hits (canonical) | Tracking params in the key | Strip known tracking params at the edge (§2) |
| Same page, permanent miss, `?b=2&a=1` vs `?a=1&b=2` | Query order not normalized | Sort parameters before keying |
| CDN serves wrong price/language variant | Meaningful param stripped from key | Allowlist it (`currency`, `lang`) — stripping is for tracking only |
| Hit rate fine, but mobile/desktop variants collide | Device signal absent from key and `Vary` | Bucketed device class in key, or separate hostnames (Part D) |
| Personalized response cached and shared | Cookie/session accidentally keyed or `public` misused | No cookies in key; `private`/`no-store` on authorized responses (Part B) |

---

## 4. Do / Don't

**Do**

- Design the key explicitly: normalized path + sorted meaningful params + necessary buckets.
- Strip tracking parameters (`utm_*`, `fbclid`, `gclid`, …) before keying.
- Watch hit ratio and top-miss URLs in CDN analytics; treat fragmentation as a bug with an owner.

**Don't**

- Ship the default key and hope — defaults fragment on the first marketing campaign.
- Put cookies, session IDs, or raw `User-Agent` in the key.
- Strip meaningful parameters (pagination, language, currency) in the name of normalization.

---

## Sources

- RFC 9111 — HTTP Caching, §4 (cache keys, stored responses)
- MDN — *HTTP caching*, *Vary*
- CDN vendor documentation — cache-key construction and query-string normalization (e.g. Cloudflare, Fastly, Akamai cache-key guides)

---
