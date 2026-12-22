# WEB.06 · Origins, same-origin policy, CORS — expanded explanations


---

# WEB.06.01 · Origin tuple — expanded explanation

## At a glance

An **origin** is the tuple **scheme + host + port**. It is the web’s security boundary: storage,
DOM access, cookie sending scope rules, and CORS all key off it. Change any component and you
have a different origin — `https://a.com` ≠ `http://a.com` ≠ `https://a.com:8443` ≠
`https://sub.a.com`. Four things worth carrying away:

1. Default ports normalize away (`https` :443, `http` :80 are implicit in serialization).
2. Subdomains are **different origins** even when cookies may be shared (Part B nuance).
3. `location.origin` / `new URL(u).origin` serialize the tuple (`"null"` when opaque, Part F).
4. *Site* (scheme + registrable domain) is the coarser relation cookies/`SameSite` reason about.

---

## 1. What it is: three components, one identity

| Component | Examples | Normalization |
|---|---|---|
| Scheme | `https`, `http`, `ws`, `wss` | Lowercased; determines default port |
| Host | `a.com`, `sub.a.com`, `127.0.0.1`, `[::1]` | Lowercased; IDNA/punycode canonicalized; trailing dot nuances per URL parser |
| Port | implicit 443/80, or `8443` | Default port for the scheme is omitted in serialization but still part of identity |

`new URL("https://a.com:443/x").origin === "https://a.com"` — the tuple is compared after
normalization, so explicit-default-port and implicit forms are the *same* origin, while a
non-default port is a different one. The tuple is the key for: DOM access between frames,
`localStorage`/IndexedDB partitioning, service-worker scope eligibility, and whether a fetch is
same-origin at all (and thus whether CORS applies, Parts B–C).

**Origin vs site.** A *site* is scheme + registrable domain (eTLD+1 via the Public Suffix List):
`a.com` and `sub.a.com` are same-site but cross-origin; `a.com` and `b.com` are cross-site.
Cookies (Part E, web-section-3) and `SameSite` are site-scoped concepts, which is why a cookie
can ride on same-site cross-origin requests while `localStorage` cannot be read across them.

---

## 2. Applying it

- **Compare origins as tuples, never as strings you sliced apart:** use `new URL(u).origin` and
  `location.origin`; hand-rolled `split('/')` comparisons break on default ports, casing, and
  credentials-in-URL.
- **Treat every subdomain as a separate security principal** for DOM/storage purposes: `app.a.com`
  cannot script `api.a.com`’s frame, read its `localStorage`, or postMessage it without checks
  (Part H) — even though a broadly-scoped cookie *can* be sent to both (web-section-3 Part E
  warns why minimal `Domain` matters).
- **Dev convenience is not production topology:** `http://localhost:5173` → `http://localhost:3000`
  is cross-origin (different port) and will exercise full CORS in development — good rehearsal,
  confusing if unrecognized.
- **File/obstructed origins** serialize as `"null"` (Part F) — origin comparisons must handle it.

---

## 3. Diagnostics

- In the console: `location.origin`, `new URL(target).origin`, and scheme/host/port separately —
  most “same site” arguments dissolve into non-default ports.
- DevTools Network shows the actual `Origin` request header; compare it byte-for-byte with the
  server’s allowlist entry (Part E consequences of mismatch).

---

## 4. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Assuming subdomains share an origin (canonical) | Site/origin conflation | Compare full tuples; design for cross-origin between subdomains |
| `:8443` staging “same app” behaves cross-origin | Non-default port changes the tuple | Include port in every topology assumption/test |
| Origin check passes locally, fails in prod | localhost ports vs prod single-origin mismatch | Test the prod topology; allowlist per-environment origins server-side (Part E) |
| `location.origin` is `"null"` | Opaque origin context (Part F) | Serve over http(s); handle opaque case explicitly |

---

## 5. Do / Don't

**Do**

- Let the URL API normalize and serialize origins; keep an explicit server-side allowlist of full origins.

**Don't**

- Split URL strings to compare origins; assume subdomains/ports share privileges.

---

## Sources

- WHATWG URL Standard — origin serialization, host parsing
- RFC 6454 / Fetch Standard — origin tuple and same-origin definitions
- MDN — *Origin*, `Location.origin`

---


# WEB.06.02 · SOP scope — expanded explanation

## At a glance

The **same-origin policy** says a script from origin A may not **read** origin B’s DOM, storage,
or responses. It does **not** stop A from *sending* requests to B or from embedding B’s passive
content. Almost every “blocked by CORS” confusion is this read/send asymmetry misdiagnosed.
Four things worth carrying away:

1. SOP blocks **reading** cross-origin responses/DOM/storage — the browser hides them from JS.
2. Requests are still **sent**: navigations, form posts, `<img>`/`<script>`/`<style>` loads happen.
3. `fetch`/XHR can send cross-origin, but the response is readable only if CORS grants it (Parts C–E).
4. Failures surface to JS as opaque `TypeError`s — no status, no headers — by design.

---

## 1. What it is: what is gated, what flows

| Capability cross-origin | Allowed by SOP? | Notes |
|---|---|---|
| Navigate / link / form POST to B | Yes (blind) | Server acts; A cannot read the result page |
| `<img>`, `<script>`, `<style>`, `<link>`, video/fonts embeds | Yes (passive load) | Executed/rendered, but pixels/data not readable *as data* (canvas taints, Part §3) |
| Read B-frame DOM, cookies, `localStorage` | **No** | The core read block; frame access throws `SecurityError` |
| `fetch`/XHR request itself | Sent | Response body/headers hidden unless CORS allows reading (Part E) |
| `canvas` pixel read of cross-origin image | **No** (taints) | `toDataURL`/`getImageData` throw until CORS-approved load |

The boundary is intentionally asymmetric: the web’s addressing system (links, embeds, forms)
predates scripting, so SOP constrains the younger, more powerful capability — programmatic
reading — rather than breaking the older one. A cross-origin `fetch` that “fails” usually
**succeeded on the wire**: the server processed it, the browser refused to show JS the answer.

---

## 2. Applying it

- **Read DevTools, not the promise:** Network panel shows the real status/headers the server sent;
  the console’s CORS message names the missing grant. Blaming the API for a browser-enforced read
  block (canonical) inverts cause and effect — check `Access-Control-Allow-Origin` first (Part E).
- **Design for blind sends where SOP allows:** analytics beacons, form posts, navigations, and
  passive embeds are SOP-compatible by nature; only *reads* need CORS grants.
- **Canvas/media reads need CORS-approved loads:** draw cross-origin images with
  `crossOrigin='anonymous'` + server `Access-Control-Allow-Origin`, or accept a tainted canvas
  (display-only, no pixel extraction).
- **JSONP is the legacy loophole, priced accordingly:** script-tag “data” executes in your origin —
  only ever for endpoints you fully trust, if at all; modern APIs use CORS.

---

## 3. Diagnostics

- Network row exists with 200 + error in console ⇒ read-blocked by CORS, server fine (§2).
- No Network row + TypeError ⇒ request never sent (mixed content, preflight failure — Part C).
- `SecurityError` on storage/DOM access ⇒ cross-origin (or opaque, Part F) principal mismatch;
  compare `location.origin` of both frames (Part A).

---

## 4. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Blaming the API for a browser read restriction (canonical) | 200 response hidden by missing CORS grant | Add correct `Access-Control-Allow-Origin` (Part E); verify in Network |
| `fetch` TypeError, “network error” | Opaque failure: CORS/preflight/mixed-content indistinguishable in JS | Console CORS message + Network panel identify which |
| Canvas export throws `SecurityError` | Cross-origin image tainted the canvas | CORS-approved image load (`crossOrigin` + ACAO) |
| Iframe DOM access throws | Cross-origin frame (Part A tuple) | `postMessage` protocol instead (Part H), never direct access |

---

## 5. Do / Don't

**Do**

- Diagnose read-blocks in DevTools Network/console before touching server logic.
- Use blind-send mechanisms where reading is unnecessary.

**Don't**

- Conclude “the API returns nothing” from a rejected `fetch` promise.
- Use JSONP with untrusted endpoints as a CORS workaround.

---

## Sources

- MDN — *Same-origin policy*, *CORS*, canvas tainting
- Fetch Standard — CORS protocol and response filtering

---


# WEB.06.03 · Simple vs preflight — expanded explanation

## At a glance

A cross-origin request is **simple** if it uses a safelisted method and only safelisted headers —
the browser sends it directly, no questions asked. Anything else triggers a **preflight**:
an automatic `OPTIONS` request asking permission before the real request goes out. Four things:

1. Simple = `GET`/`HEAD`/`POST` + safelisted headers (+ safelisted `Content-Type` values for POST).
2. Custom headers (`Authorization`, `X-*`), or methods like `PUT`/`DELETE`/`PATCH`, preflight.
3. `application/json` POST is **not** simple (non-safelisted content type) — a common surprise.
4. Preflight costs a full round trip; on every call, that doubles latency (canonical failure).

---

## 1. What it is: the safelist contract

| Dimension | Safelisted (simple) | Triggers preflight |
|---|---|---|
| Method | `GET`, `HEAD`, `POST` | `PUT`, `DELETE`, `PATCH`, others |
| Content-Type (POST) | `application/x-www-form-urlencoded`, `multipart/form-data`, `text/plain` | `application/json`, `application/*+json`, anything else |
| Headers | `Accept`, `Accept-Language`, `Content-Language`, safelisted `Content-Type`, single-range `Range` | `Authorization`, `X-Request-Id`, any custom/vendor header |

A preflight is a browser-generated `OPTIONS` carrying `Origin`,
`Access-Control-Request-Method`, and `Access-Control-Request-Headers` (the non-safelisted list).
The server answers with `Access-Control-Allow-Origin/-Methods/-Headers` (and `-Credentials`,
`-Max-Age`, Parts D–E). Only on pass does the real request fire; on fail, the app request is
**never sent** and JS sees an opaque rejection (Part B). Preflights carry **no credentials and no
body-based auth** — an `OPTIONS` handler that demands a token will fail every browser on earth.

---

## 2. Applying it

- **Budget the round trip:** every non-simple call pays `OPTIONS` RTT *before* the request RTT
  (mitigated by caching, Part D). A chatty UI making `Authorization`-bearing calls per keystroke
  doubles each call’s latency floor — batch, debounce, or cache the preflight (Part D).
- **Know your triggers in review:** switching a POST body to JSON, adding an `X-Trace-Id` header,
  or moving auth from cookie to `Authorization` each flips a simple call into a preflighted one.
  Same-origin calls never preflight — the trigger is cross-origin *plus* non-simple shape.
- **`Content-Type: text/plain` hacks** to dodge preflight (sending JSON bytes as text) are a
  deliberate trade with server parsing consequences; acceptable only when consciously chosen, and
  they do not dodge custom-header preflights at all.
- **Server preflight handlers must be unconditional and fast:** no auth, no business logic, correct
  allow-lists — framework CORS middleware exists precisely for this; hand-rolled handlers that
  401 the `OPTIONS` are the classic self-own.

---

## 3. Diagnostics

- Network waterfall shows the `OPTIONS` row (preflight) directly before the real request — its
  absence/presence is the whole diagnosis.
- Console CORS errors name the exact missing grant (method/header/origin) the preflight lacked.
- Count preflights per user action in traces; a rising count after a header change confirms §2.

---

## 4. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Custom `Authorization` header doubles latency per call (canonical) | Non-simple ⇒ preflight RTT before every call | Cache preflight (Part D); batch calls; same-origin/BFF where apt |
| JSON POST “randomly” preflights | `application/json` is non-safelisted | Expected — configure CORS allow-headers/methods server-side |
| Preflight 401s, real request never sent | `OPTIONS` handler requires auth | Unconditional CORS middleware handling `OPTIONS` |
| Works in curl/Postman, fails in browser | Tools don’t preflight or enforce SOP | Test in a real browser; read console CORS message |

---

## 5. Do / Don't

**Do**

- Treat preflight as a budgeted round trip; cache it (Part D) and keep simple requests simple.

**Don't**

- Require authentication on `OPTIONS`; add custom headers without counting their preflight cost.

---

## Sources

- Fetch Standard — CORS-safelisted request, preflight protocol
- MDN — *CORS*, *simple requests*, preflight requests

---


# WEB.06.04 · Preflight caching — expanded explanation

## At a glance

Browsers cache successful preflights for `Access-Control-Max-Age` seconds, keyed by origin, URL,
and credentials mode — so the `OPTIONS` round trip (Part C) is paid once per window, not per
call. Misconfigured, a chatty cross-origin UI pays it before *every* request. Four things:

1. `Access-Control-Max-Age` (seconds) bounds reuse; the spec ceiling discussed is **86400**
   (24 h) *where policy allows* — shipped browser caps are lower and vary.
2. Cache key includes the target URL: per-endpoint preflights don’t share entries.
3. Any change in method/headers/credentials mode is a different cache entry.
4. Preflight cache is per-browser-profile memory — clearing cookies/site data clears it too.

---

## 1. What it is: the permission slip’s expiry

On a passing preflight, the browser stores: *this origin may use these methods/headers on this
URL until T+max-age*. Subsequent non-simple calls inside the window skip `OPTIONS` entirely.
Outside it, one fresh preflight re-earns the window. The server controls the window via
`Access-Control-Max-Age` on the preflight response, subject to browser caps (historically
Chromium ~2 h, Firefox up to 24 h — treat the canonical 86400 as the *policy* ceiling, set lower
where security posture demands shorter windows, e.g. after permission model changes).

Failure of the opposite kind matters too: a long window means a revoked permission (header or
method removed server-side) stays usable *by that browser* until expiry — the real request will
still be authorized server-side, so security never depended on the cache; only latency did.

---

## 2. Applying it

- **Set a deliberate max-age** (minutes-to-hours is the usual sane band) on preflight responses;
  the framework default of “no header” often means a short implicit window in some browsers.
- **Reduce per-URL key spaces:** preflight cache is per URL, so 200 distinct REST endpoints each
  earn their own slip. Batching chatty calls, stable URL shapes (no per-request IDs in paths),
  and consolidating endpoints multiply the cache’s value.
- **Keep the non-simple shape stable:** toggling custom headers or `credentials` modes between
  calls fragments entries. One consistent call shape per endpoint = one slip per window.
- **Measure it:** count `OPTIONS` rows per user session in Network/analytics. “An OPTIONS before
  every request” (canonical) with max-age set correctly almost always means per-URL fragmentation
  or alternating call shapes (§2), not a missing header.

Note the boundary: caching applies to *preflight permission*, never to the API response itself
(that remains `Cache-Control`, web-section-3 Part B), and never across different origins.

---

## 3. Diagnostics

- Network filter `OPTIONS`: frequency per endpoint/origin is the whole story.
- Hard-reload vs soft navigation: preflight rows that vanish on soft nav confirm cache hits.
- Effective window = server header value clamped by browser cap — check both before tuning.

---

## 4. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| `OPTIONS` before every request in a chatty UI (canonical) | Missing/short max-age, or per-URL fragmentation | Set max-age; stabilize URLs/call shapes; batch |
| Permissions change takes hours to reach a browser | Long cached preflight window | Shorten max-age during incidents; real auth still server-enforced (§1) |
| Preflight cache “ignores” the 86400 you set | Browser cap lower than policy ceiling | Set within shipped caps; window is min(server, cap) |
| Cache works in one browser only | Per-engine caps/keys differ | Verify per target browser; don’t assume parity |

---

## 5. Do / Don't

**Do**

- Set `Access-Control-Max-Age` deliberately; keep call shapes/URLs stable to maximize reuse.

**Don't**

- Leave max-age unset and debug latency blind; put per-request IDs in preflighted URLs.

---

## Sources

- Fetch Standard — preflight cache (value caps, keying)
- MDN — *Access-Control-Max-Age*, preflight caching

---


# WEB.06.05 · Credentials and wildcards — expanded explanation

## At a glance

Credentialed cross-origin reads (cookies, HTTP auth, TLS client certs) are the strict case:
the server must **echo the exact request origin** in `Access-Control-Allow-Origin`, never `*`,
and affirm with `Access-Control-Allow-Credentials: true`. Get this wrong and cookies are
silently dropped and responses hidden — the most common CORS misconfiguration. Four things:

1. Client side: `fetch(url, { credentials: 'include' })` opts into sending/receiving cookies.
2. Server side: exact-origin echo + `Allow-Credentials: true`; echo only allowlisted origins.
3. `*` is valid only for **non-credentialed** reads; wildcards don’t satisfy credentialed mode.
4. Cross-site cookies additionally need `SameSite=None; Secure` (web-section-3 Part E).

---

## 1. What it is: the strict-mode contract

| Side | Requirement for credentialed reads |
|---|---|
| Request | `credentials: 'include'` (or `same-origin` for same-origin); browser sends cookies for the target’s scope |
| Preflight response | `Access-Control-Allow-Credentials: true`; `Access-Control-Allow-Origin: <exact Origin>`; allow-lists for methods/headers actually used |
| Actual response | Same exact echo + `Allow-Credentials: true`; response readable, `Set-Cookie` storable |

`Access-Control-Allow-Origin: *` with credentials fails closed in the browser: the response is
blocked and any `Set-Cookie` is dropped — “cookies silently dropped on cross-origin fetch”
(canonical) is exactly this gate, not a cookie bug. Wildcard *values* for methods/headers
(`Access-Control-Allow-Headers: *`) likewise do not count as grants in credentialed mode in
current spec behaviour — enumerate them.

**The echo must come from an allowlist.** Reflecting any `Origin` header back with
`Allow-Credentials: true` hands every website on earth authenticated read access to your API
with the victim’s cookies attached. The safe pattern is a server-side list of full origins
(Part A tuples) → echo the matched one → `Vary: Origin` so caches don’t mix grants (web-section-3
Part D, CORS `Vary` applies).

---

## 2. Applying it

- **Decide the credential model first:** cookie-session APIs (BFF/first-party) vs bearer-token
  APIs (no cookies to send, but `Authorization` still makes calls non-simple, Part C). The CORS
  contract differs; write it down before configuring headers.
- **Client/server pair checklist for cookie auth cross-origin:** `credentials:'include'` +
  exact-origin echo + `Allow-Credentials` + `SameSite=None; Secure` cookies + CORS `Vary: Origin`
  (+ preflight grants, Part C/D). Missing any one link fails silently at a different layer.
- **Token APIs:** `Authorization` header + allowlisted echo (no `*` needed even without cookies
  once you want origin restriction — and you do); never reflect arbitrary origins.
- **Test the negative case:** a disallowed origin must get no echo (blocked read) while same-origin
  and allowlisted origins work. A config that “works for everyone” is misconfigured by definition.

---

## 3. Diagnostics

- Console message names the exact failed grant (“credentials mode” / wildcard mismatch).
- Network: compare request `Origin` vs response `Access-Control-Allow-Origin` byte-for-byte, and
  check `Access-Control-Allow-Credentials` presence on both preflight and actual responses.
- Cookies panel: is the cookie present, scoped right (`SameSite=None; Secure` for cross-site),
  and being sent (Request headers `Cookie:`) — three different failure points, one symptom.

---

## 4. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Cookies silently dropped on cross-origin fetch (canonical) | `ACAO: *` in credentialed mode, or credentials omitted | Exact-origin echo + `Allow-Credentials: true` + `credentials:'include'` |
| Login works same-origin, breaks cross-origin | Cookie lacks `SameSite=None; Secure` for cross-site | Scope cookies per Part E; reconsider same-site topology |
| Any origin can read authenticated API | Blind `Origin` reflection + credentials true | Allowlist echo only; `Vary: Origin` |
| Preflight passes, actual response blocked | Grants present on OPTIONS, missing on actual response | Configure both responses identically |

---

## 5. Do / Don't

**Do**

- Allowlist full origins server-side; echo matched origin; enumerate methods/headers; `Vary: Origin`.

**Don't**

- Use `*` anywhere in credentialed mode; reflect arbitrary `Origin` with credentials allowed.

---

## Sources

- Fetch Standard — CORS credentialed requests, wildcard rules
- MDN — *CORS*, `Access-Control-Allow-Credentials`, credentialed requests

---


# WEB.06.06 · Opaque origins — expanded explanation

## At a glance

Some contexts have no origin tuple to serialize as `scheme://host:port`; their serialized origin
is the string **`"null"`** — an *opaque origin*. Sandboxed frames without `allow-same-origin`
and `file://` documents are the everyday cases, and they behave differently everywhere origins
matter: storage access, DOM access, `postMessage` validation. Four things:

1. `<iframe sandbox>` **without** `allow-same-origin` gets a unique opaque origin per frame.
2. Storage APIs (`localStorage`, IndexedDB, Cache Storage) then throw `SecurityError`.
3. `file://` origins are browser-variable (opaque in Chromium; shared-ish elsewhere) — don’t build on them.
4. `"null"` is indistinguishable between senders — origin checks must handle it as its own case.

---

## 1. What it is: contexts without a principal

An opaque origin is a one-off principal that matches nothing else — not even another opaque
context. It arises when the embedding explicitly strips origin (`sandbox` without
`allow-same-origin`), when the URL scheme has no origin concept (`data:` documents, `file://` in
strict engines), or on certain cross-origin redirect chains. Consequences broadcast from the
single fact “no tuple”: `location.origin === "null"`, storage partitioned/denied, DOM access to
any parent (even same-file parents) blocked, cookies treated in third-party-like partitioned
fashion or withheld depending on context — all while `allow-scripts` content still runs.

The sandbox token pair is the security hinge: `allow-same-origin` restores the tuple *and*
lets the sandboxed content remove its own sandbox attribute; tokens are chosen as a set, and
`allow-scripts` + `allow-same-origin` together approximate *no sandbox* for same-origin content —
a combination to grant only when that equivalence is intended.

---

## 2. Applying it

- **Serve local files over http(s)** (canonical): a localhost dev server gives frames a real tuple,
  working storage, and consistent CORS. `file://` debugging of storage/frame behaviour measures
  an engine-specific edge case, not your app.
- **Expect storage throws in sandboxed frames** (canonical): wrap `localStorage` access in
  feature-detect + try/catch; if the frame legitimately needs storage, grant `allow-same-origin`
  consciously (understanding §1’s equivalence) or move storage to the parent via `postMessage`
  (Part H).
- **Origin checks:** treat `"null"` as *untrusted-by-default* in message handlers (Part H) —
  many unrelated opaque contexts share the string, so equality with `"null"` proves nothing
  about *which* context sent.
- **Workers/data URLs/Blob URLs** inherit creator origins in most cases (blob) or opaque (data:) —
  know which principal your worker/frame actually runs as before assuming storage/CORS behaviour.

---

## 3. Diagnostics

- `location.origin` in the affected frame: `"null"` confirms the diagnosis in one expression.
- Console `SecurityError` stack on storage access inside the frame is the canonical signature.
- Remove the frame from `sandbox` (or add the token) in a test page: behaviour delta confirms
  the token, not your code, is the variable.

---

## 4. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| `localStorage` throws in a sandboxed frame (canonical) | Opaque origin (no `allow-same-origin`) | Grant token consciously, or parent-mediated storage via postMessage |
| Works over `file://` in one browser, breaks in another | Engine-variable file origins | Develop/serve over http(s) localhost |
| Origin check passes for unknown senders | `"null" === "null"` matches unrelated opaque contexts | Treat `"null"` as untrusted; validate `event.source` (Part H) |
| Sandboxed frame escapes its sandbox | `allow-scripts` + `allow-same-origin` on same-origin content | Grant pairs only when the equivalence is intended (§1) |

---

## 5. Do / Don't

**Do**

- Serve development over http(s); feature-detect storage in embedded/sandboxed contexts.

**Don't**

- Build storage/frame logic on `file://` behaviour; trust `"null"` origin equality as authentication.

---

## Sources

- WHATWG HTML Standard — sandboxing, opaque origins, `sandbox` tokens
- MDN — *Origin*, iframe `sandbox`, `localStorage` errors

---


# WEB.06.07 · Cross-origin isolation — expanded explanation

## At a glance

**Cross-origin isolation** is the opt-in regime — `Cross-Origin-Opener-Policy: same-origin` plus
`Cross-Origin-Embedder-Policy: require-corp` on the document — that makes the page
`crossOriginIsolated`, unlocking `SharedArrayBuffer` and full-resolution timers. Without it,
those APIs are silently absent, and threaded WASM fails with no obvious error. Four things:

1. Both headers together, on the main document, are required for the isolated context.
2. `crossOriginIsolated` (not a thrown error) is the feature test — absence is the failure mode.
3. COEP makes cross-origin subresources need CORS/CORP grants, or they simply will not load.
4. COOP `same-origin` severs `window.opener` references to cross-origin openers.

---

## 1. What it is: opting out of the shared web

Isolation trades ambient cross-origin reachability for capability: the document promises that
its browsing context group contains only same-origin (or explicitly granted) participants, so
side-channel surfaces shrink enough to re-enable precise timers and shared memory. Mechanically:

- **COOP (`Cross-Origin-Opener-Policy: same-origin`)** puts the document in its own
  browsing-context group; cross-origin opener/openee references (`window.opener`) are severed —
  OAuth popup flows must use `postMessage` broadcasts or `same-origin-allow-popups` variants.
- **COEP (`Cross-Origin-Embedder-Policy: require-corp`)** blocks no-cors cross-origin subresource
  loads (classic `<script src>`, `<img>`, stylesheets) unless the resource opts in via CORS
  (`Access-Control-Allow-Origin`) or `Cross-Origin-Resource-Policy` headers — the embed must
  *present credentials of isolation*, per resource.
- The capability gate is `crossOriginIsolated === true`; `SharedArrayBuffer` exists only inside
  it, and `performance.now()` resolution is coarsened outside it. `credentialless` is the looser
  COEP mode (no-cors loads allowed but uncredentialed) where full `require-corp` is impractical.

---

## 2. Applying it

- **Feature-detect, don’t assume:** gate threaded-WASM/SharedArrayBuffer paths on
  `window.crossOriginIsolated && typeof SharedArrayBuffer !== 'undefined'`; degrade to the
  single-thread build with a clear UI state, because outside isolation the APIs are *absent*,
  not throwing — the canonical “fails with no obvious error.”
- **Audit every cross-origin subresource** before enabling COEP: each script/image/font/iframe
  needs CORS or CORP headers from its host, or it breaks *at load* (console names the resource
  and the missing grant). Third-party tags are the usual long tail; `credentialless` trades
  credentialed embeds for isolation where acceptable.
- **Popup/OAuth flows:** expect `window.opener` to be `null` cross-origin under COOP;
  switch result delivery to `postMessage` (Part H) or the allow-popups COOP variant consciously.
- **Headers must reach the document** (and isolation expectations apply to workers/frames that
  need the capability): a CDN rule stripping or never setting COOP/COEP silently de-isolates the
  page while the app believes itself isolated — assert `crossOriginIsolated` in smoke tests.

---

## 3. Diagnostics

- Console: `crossOriginIsolated`, response headers on the document request. Headers present +
  `false` ⇒ a subresource/frame broke the chain; headers absent ⇒ delivery layer stripped them.
- Failed subresource rows in Network (blocked by COEP) name each missing CORS/CORP grant.
- WASM feature path: log which branch (threaded vs fallback) actually executed in production —
  absence of the threaded branch is the bug report, however silent locally.

---

## 4. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| WASM threads fail with no obvious error (canonical) | Not cross-origin isolated; `SharedArrayBuffer` absent | COOP+COEP on document; feature-gate with fallback |
| Third-party scripts/images stop loading after enabling COEP | Subresources lack CORS/CORP grants | Add grants per resource, or `credentialless` mode |
| OAuth popup result never arrives | COOP severed `window.opener` | `postMessage` result flow or allow-popups variant |
| Headers set in app, isolation still false | CDN/server stripped headers, or capability frame not isolated | Assert headers + `crossOriginIsolated` in tests (§2) |

---

## 5. Do / Don't

**Do**

- Gate capabilities on `crossOriginIsolated`; audit subresource grants before enabling COEP.

**Don't**

- Assume threaded WASM fails loudly; enable COEP without a subresource inventory.

---

## Sources

- MDN — *Cross-origin isolation*, COOP/COEP/CORP, `crossOriginIsolated`
- WHATWG/HTML & Fetch — browsing context groups, embedder policies

---


# WEB.06.08 · postMessage safety — expanded explanation

## At a glance

`postMessage` is the sanctioned channel across origins — and a classic injection path when its
two checks are skipped. The sender must name an exact `targetOrigin`; the receiver must validate
`event.origin` (and usually `event.source`) and never trust the payload’s shape. Four things:

1. **Sender:** always a specific `targetOrigin` — `"*"` delivers to whoever holds the window.
2. **Receiver:** verify `event.origin` against an allowlist *before* reading `event.data`.
3. **Payload:** structured-clone data is attacker-shaped; validate schema, never `eval`/`innerHTML`.
4. Opaque senders report origin `"null"` (Part F) — handle as untrusted, check `source` too.

---

## 1. What it is: the two-sided contract

**Sending.** `otherWindow.postMessage(message, targetOrigin)` dispatches only if the receiving
window’s origin matches `targetOrigin` (exact serialized origin, or `"/"` for same-origin in
legacy form). `targetOrigin: "*"` removes the gate: any page that obtains the window reference —
a parent that embeds you, a malicious site that opened you as a popup — receives the message,
tokens included (canonical leak). Timing matters too: a message posted before the receiver’s
listener exists is lost, and a message posted to a navigated/different-origin window silently
drops when origins mismatch — silence in both directions, debugged only by logging both sides.

**Receiving.** The `message` event carries browser-set `origin` (unforgeable, except the
`"null"` ambiguity of Part F), `source` (the exact `Window` object), `data` (structured clone —
any shape, including objects with hostile keys), and `ports` for `MessageChannel` setups.
Validation order is the security content: check `origin` (allowlist of full tuples, Part A) →
check `source` when a specific frame window is expected → *then* parse/validate `data` against a
schema → only then act (render, store, execute). Reversals of that order — acting on `data`
first, validating later — are the bugs.

---

## 2. Applying it

- **Tokens never travel under `"*"`.** Auth/session handoffs, payment results, SSO assertions:
  exact `targetOrigin` from the known counterparty origin, exact `event.origin` check on receipt.
  If the counterparty origin is genuinely dynamic, the design needs a handshake that establishes
  it (challenge/nonce from a trusted channel), not a wildcard.
- **Treat `data` as untrusted input with the same discipline as a request body** (web-section-2
  error/validation contract): type-check fields, bound sizes, allowlist keys before merging
  (`Object.assign` of attacker objects invites prototype pollution), and never feed it to
  `innerHTML`, `eval`, `Function`, or a sink that executes.
- **Check `event.source` for frame protocols:** when a specific embedded frame is the only
  trusted peer, origin equality + source identity together close the “other window at same origin
  but wrong frame” gap (multiple frames share an origin).
- **Length/shape bounds:** cap payload size expectations, handle transferable/`MessagePort`
  cases deliberately, and remove listeners on teardown — orphan handlers are stray entry points.

---

## 3. Diagnostics

- Log `{origin, source === expectedWindow, dataType}` at the listener during development; the
  first two fields name nearly every integration failure (wrong origin string vs. never delivered).
- Sender-side silence ⇒ check `targetOrigin` against the receiver’s *current* `location.origin`
  (Part A normalization, Part F `"null"`).
- Reproduce the leak case in a test page: embed the receiver under an attacker origin with `"*"`
  and watch the token arrive — the canonical failure, made visible.

---

## 4. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| `targetOrigin: "*"` leaks tokens to any embedded frame (canonical) | Wildcard delivery gate removed | Exact counterparty origin; validate on receipt too |
| Handler fires for unexpected windows | `origin` never checked (or checked after use) | Allowlist-first validation order (§1) |
| XSS via message payload rendered as HTML | Untrusted `data` fed to a sink | Schema validation; text-only rendering; no eval |
| Messages vanish with no error | `targetOrigin` mismatch or listener not yet registered | Log both sides; ready-handshake instead of fire-and-hope |

---

## 5. Do / Don't

**Do**

- Specific `targetOrigin` out; origin-allowlist (+ source) in; schema-validate `data` before use.

**Don't**

- Broadcast secrets with `"*"`; act on payload before validating provenance; merge untrusted objects blindly.

---

## Sources

- MDN — `Window.postMessage`, `MessageEvent` (`origin`, `source`, `data`)
- WHATWG HTML Standard — cross-origin messaging and `targetOrigin` matching

---
