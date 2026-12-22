# WEB.02 · HTTP semantics, methods, status codes — expanded explanations


---

# WEB.02.01 · Methods and idempotency — expanded explanation

## At a glance

An HTTP method is the **verb** of a request: it declares what the request intends to do to the
resource at the target URL. **Idempotency** declares what happens if the same request is sent
again: an idempotent method can be repeated any number of times with the same intended effect
on server state as sending it once. That single property decides what may be retried
automatically after a network failure whose outcome is unknown — which is why this is P0.

Five things worth carrying away:

1. **GET, HEAD, PUT, DELETE are idempotent. POST is not. PATCH is not guaranteed.**
2. Idempotency is about **server state effect**, not identical responses (a second DELETE may
   return 404; the state — resource gone — is the same).
3. The dangerous moment is the **ambiguous timeout**: response lost, outcome unknown. Retry is
   safe only if the operation is idempotent or carries an idempotency key (Part H).
4. **Safe ⊊ idempotent ⊊ all methods.** Safety (Part B) is the stricter promise.
5. Browsers, proxies, and fetch wrappers already retry on stale connections (web-section
   Part E §5) — for POST that retry is only safe with a key.

---

## 1. What it is: the method table

| Method | Intended semantics | Typical use | Body? |
|---|---|---|---|
| **GET** | Retrieve representation of target | read page/data | no (ignored if sent) |
| **HEAD** | GET without response body | health checks, cache validation | no |
| **POST** | Submit data to target for processing/creation | create order, login, form submit | yes |
| **PUT** | Replace target entirely with supplied representation | full update of a known resource | yes |
| **PATCH** | Apply partial modification | update some fields | yes |
| **DELETE** | Remove target | delete record | usually no |
| **OPTIONS** | Ask what methods/options target supports | CORS preflight (`WEB.06.03`) | no |
| **TRACE** | Echo request back (diagnostic) | legacy debugging; disabled almost everywhere | no |
| **CONNECT** | Establish tunnel through proxy | HTTPS proxying | special |

Methods are not decoration on the URL; the same URL with a different method is a different
operation (`GET /orders/42` reads, `DELETE /orders/42` removes, `POST /orders` creates). Route
design therefore pairs **resource URL + method**, never URL alone (Framework routing, `FW §7`).

---

## 2. Idempotency, precisely

> A method is idempotent if the intended effect on server state of N identical requests equals
> the effect of 1.

| Method | Idempotent? | Why |
|---|---|---|
| GET, HEAD | yes (and safe, Part B) | read-only by definition |
| PUT | **yes** | full replacement: putting the same representation twice leaves the same state |
| DELETE | **yes** | after first call the resource is gone; later calls change nothing (status may differ: 200/204 → 404) |
| POST | **no** | each call is a new submission: two POSTs usually mean two orders, two messages, two charges |
| PATCH | **not guaranteed** | depends on the patch operation: "set name to X" repeated is harmless; "increment counter" / "append line" repeated is not. The method makes no promise either way |
| OPTIONS, TRACE | yes (safe) | enquiry only |

Two clarifications that prevent most misuse:

- **Response may differ; effect may not.** Idempotency constrains state, not bytes returned.
  Timestamps, request IDs, and ETags changing between repetitions do not break it.
- **Idempotent ≠ safe to fire and forget.** PUT/DELETE are idempotent but still *change* state
  (Part B). Idempotency licenses **retry**, not accidental invocation.

---

## 3. The ambiguous timeout (why retries exist at all)

```
Client ── POST /api/orders ──────────► Server processes, creates order #42
Client ◄── (response lost on the way) ── Server begins reply
Client: "Did it work? Unknown."
```

Three possible worlds, indistinguishable from the client: server never received it, received
and failed before committing, or committed and the reply vanished. Retry resolves worlds 1–2
correctly by succeeding, and **duplicates world 3** — unless the operation is idempotent or
keyed (Part H). This timeline is the entire practical content of the concept.

Corollary behaviours already baked into platforms:

- **Browsers/proxies retry automatically** on a stale reused connection (web-section Part E §5)
  and for safe/idempotent failures; a POST retried this way without a key is a latent duplicate.
- **`fetch()` itself does not retry.** Retry loops are application code; the method check
  belongs there, in one place, not scattered per call site.
- **Timeouts are not failures of intent, subjects of it:** slow ≠ failed. A generous timeout
  plus idempotent retry beats a short timeout plus blind retry.

---

## 4. PATCH nuance

PATCH is the method teams most often mislabel. Its contract is "partial update," and partial
updates come in two kinds:

| Patch operation | Repeated effect | Idempotent in practice? |
|---|---|---|
| Set fields to values (`{"name":"Asha"}`) | same state after each | yes, operationally |
| Merge/replace array members by position | same final array | usually |
| Increment, append, apply delta, toggle | accumulates | **no** |

Because the *method* does not guarantee which kind an endpoint implements, treat PATCH as
non-idempotent for retry purposes unless the endpoint's contract explicitly promises
set-semantics. When in doubt and retries matter, prefer PUT (full replacement) for retryable
updates, or attach an idempotency key (Part H).

---

## 5. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Duplicate order / double charge after a network hiccup | Automatic or manual retry of POST (canonical failure) | No naked POST retry: idempotency key (Part H) or idempotent redesign |
| Duplicate emails/messages sent | Retried POST that had already committed before timeout (§3) | Keyed writes; treat timeout as unknown, reconcile via key lookup |
| PUT update silently wipes fields | PUT is full replacement; client sent partial object | Send complete representation, or use PATCH for partial updates |
| Second DELETE "fails" and alarms monitoring | 404 on already-deleted resource read as error | Treat DELETE-then-404 as desired end-state in clients; alert on state, not code alone |
| Retry storm against a sick server | Retrying non-idempotent or all methods with no backoff | Retry only idempotent/keyed, with exponential backoff + jitter (`WEB.02.03`, Part C) |
| Health check creates data | HEAD/GET handler with side effects (Part B) | Audit handlers: safe methods must not mutate |

---

## 6. Diagnostics

- In DevTools, the method is the first token of every Network row — check it before the URL.
- For duplicates: correlate client retry logs with server request IDs / idempotency-key store
  (Part H). Two server-side creations from one user intent is the signature.
- Test retry behaviour deliberately: throttle network to Slow 3G, drop connection mid-POST
  (DevTools request blocking / offline toggle between send and reply), and observe whether the
  retry path creates one effect or two.

---

## 7. Do / Don't

**Do**

- Retry freely: GET, HEAD, PUT, DELETE. Retry POST/PATCH only with an idempotency key.
- Design PUT as genuine full replacement; document PATCH set-vs-delta semantics per endpoint.
- Treat timeout as *unknown outcome*, not failure; reconcile uncertain writes by key/status endpoint.
- Centralise retry policy (method-aware, backoff, max attempts) in one client wrapper.

**Don't**

- Retry POST because the user double-clicked, the socket reset, or the promise rejected.
- Label an endpoint idempotent because it "usually works twice."
- Use POST to tunnel reads/writes that PUT/GET semantics would make safely retryable (RPC-style APIs accept this trade-off explicitly, with keys).

---

## Sources

- RFC 9110 — HTTP Semantics, §9 Methods (idempotent and safe definitions, per-method contracts)
- MDN, *HTTP request methods* (browser behaviour, retry implications)
- Stripe API idempotency documentation (canonical key-based write semantics, Part H)

---


# WEB.02.02 · Safe vs unsafe methods — expanded explanation

## At a glance

A **safe** method is one that is *read-only by contract*: the server must not change state in
response to it (beyond incidental effects like logging). GET, HEAD, OPTIONS, and TRACE are
safe. Everything else — POST, PUT, PATCH, DELETE — is **unsafe**: it may mutate state.

Safety is stricter than idempotency (Part A), and it exists for one reason: **powerful automatic
actors — browser prefetchers, crawlers, link scanners, caches, monitors — assume safe methods
can be fired freely, repeatedly, by machines, without asking.** A GET that deletes violates
every one of those assumptions at once.

Five things worth carrying away:

1. **Safe = GET, HEAD, OPTIONS, TRACE.** Safe methods must not mutate application state.
2. **Unsafe ≠ dangerous.** POST creating an order is exactly its job; unsafe means "may change
   state," not "should not be called."
3. **Machines fire safe methods without humans:** prefetch, prerender speculation, crawlers,
   uptime monitors, email link scanners. Each is a potential accidental user of any GET endpoint.
4. **Mutations belong behind POST/PUT/PATCH/DELETE** — via forms, fetch calls, or buttons that
   invoke them — never in links, image URLs, or query parameters.
5. Safe ⊊ idempotent: every safe method is idempotent; PUT/DELETE are idempotent but unsafe.

---

## 1. What it is: the safety contract

RFC 9110 defines safe methods as those whose semantics are *essentially read-only*: the client
requests a representation; the server must not change the state of the origin server (incidental
effects such as logging, analytics counting, or cache updates that do not alter the represented
state are tolerated — application state is not).

| Method | Safe? | Idempotent? (Part A) | Machines may fire it freely? |
|---|---|---|---|
| GET | **safe** | yes | yes — prefetch, crawl, retry |
| HEAD | **safe** | yes | yes — monitors, validation |
| OPTIONS | **safe** | yes | yes — capability/CORS probes |
| TRACE | **safe** (deprecated in practice) | yes | rarely; disabled for security |
| POST | unsafe | no | never automatically |
| PUT | unsafe | yes | only as deliberate retry of own intent |
| PATCH | unsafe | not guaranteed | never automatically |
| DELETE | unsafe | yes | never automatically |

The Venn in one line: **safe ⊂ idempotent ⊂ all methods.** PUT and DELETE sit in the middle
ring — retryable by their owner, never fireable by a stranger's automation.

---

## 2. Who relies on safety (the failure mechanism)

The canonical failure — *link prefetch deletes a record* — is one instance of a general law:
**any URL a machine can guess will eventually be fetched by a machine.** Concretely:

- **Browser prefetch/prerender** (web-section Part G): speculative loads fire only safe-method
  requests. A `GET /todos/42/delete` link in a list becomes a deletion when the list renders
  near the viewport.
- **Crawlers and link checkers:** follow every `href` indiscriminately, including "delete",
  "logout", "unsubscribe", "confirm" links. Logged-out crawls merely 404; crawls carrying a
  session (internal tools, preview bots) act with your credentials.
- **Email security scanners** (the modern classic): corporate mail gateways pre-fetch every
  link in incoming mail to inspect it. One-click unsubscribe/confirm links — GET endpoints that
  mutate — are silently consumed before the human ever clicks.
- **Uptime monitors and retrying intermediaries:** HEAD/GET health probes and automatic retries
  on connection failure assume firing again is harmless (Part A §3). A mutating GET turns a
  monitor into an attacker with a metronome.
- **The `<img>` classic:** `<img src="https://app.example.com/logout">` in any page/email an
  admin views triggers a credentialed GET. State-changing GETs are CSRF without even needing a form.

Design consequence: **safe methods must be safe against fully automatic, repeated, credentialed
firing by software you do not control.** If an endpoint would mind being fetched 1,000 times by
a bot at 3 a.m., it is not a safe-method endpoint.

---

## 3. Design rules that follow

1. **GET endpoints only read.** Query params select/filter; they never instruct mutation.
   `GET /items/42/delete` is two bugs in one URL.
2. **Mutations are method + intent:** forms use POST (with CSRF tokens where cookie-authenticated,
   `SEC §3`); fetch clients use POST/PUT/PATCH/DELETE explicitly; destructive actions get a
   confirmation step that itself ends in an unsafe method.
3. **Links navigate; buttons act.** `<a href>` is a safe-method promise. An action styled as a
   link must still issue an unsafe request via script/form — the URL in the address bar after
   acting should never be replayable to repeat the act.
4. **Email links are reads or tokenised intents, not executions.** One-click links should land
   on a confirmation/interstitial page (safe GET) whose POST performs the change — this single
   pattern also defeats mail-scanner prefetch consumption.
5. **HEAD is GET's shadow.** Anything true of GET safety is true of HEAD: headers-only probes
   must not mutate either (a HEAD that increments a counter will be hammered by monitors).
6. **Logout is a mutation.** `GET /logout` logs users out because a prefetcher, crawler, or
   `<img>` tag visited it. Logout belongs behind POST (session cookie spec guidance agrees).

---

## 4. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Record deleted after someone merely viewed a list | Delete exposed as GET link; prefetcher/crawler fired it (§2) | Move deletion to DELETE/POST behind a button; audit `href`s for action words |
| Users logged out "randomly" | `GET /logout` fired by prefetch/monitor/img tag | POST-only logout |
| Unsubscribe/confirm links consumed before click | Mail security scanner prefetching mail links (§2) | Interstitial confirm page; mutation on POST |
| Metrics double-current: GET endpoint counters climb | Side effects (counters, "mark seen", provisioning) hidden in GET/HEAD probes | Remove mutations from safe handlers; move counters to the unsafe action |
| Bot traffic creates records | Creation reachable via GET with query params | Creation behind POST; require intent+auth; robots rules are not a control |
| CSRF via image tag | State-changing GET with cookie auth (§2) | Unsafe method + CSRF token / SameSite posture (`SEC §3`, `WEB.03.05`) |

---

## 5. Diagnostics

- **Route audit:** list every GET/HEAD route and ask of each handler: "Does this write anything
  an observer would miss?" Log lines are fine; rows, flags, sessions, and counters are not.
- **Link audit:** grep templates for action verbs in `href` (`delete`, `remove`, `logout`,
  `confirm`, `activate`, `publish`) reachable by GET.
- **Access-log reading:** look for prefetcher/crawler/monitor user agents on action URLs, and
  for GETs whose typical client is a scanner. The log will show the machine that fired it.

---

## 6. Do / Don't

**Do**

- Keep GET/HEAD/OPTIONS strictly read-only; enforce it in route design and review.
- Put every mutation behind POST/PUT/PATCH/DELETE with appropriate auth/CSRF posture.
- Make email links land on a safe interstitial; execute on POST.
- Treat "a bot will eventually fetch every URL" as a design axiom.

**Don't**

- Expose delete/logout/confirm/publish as links.
- Hide side effects in GET handlers ("just mark it read").
- Rely on `robots.txt`, obscurity, or "users won't click that" as safety controls.
- Assume idempotent implies safe: DELETE is retryable by its owner and catastrophic from a prefetcher.

---

## Sources

- RFC 9110 — HTTP Semantics, §9.2 safe methods definition and designer obligations
- MDN, *HTTP request methods* (safe/idempotent table and browser automation notes)
- PortSwigger / OWASP guidance on CSRF via state-changing GET (SEC cross-reference)

---


# WEB.02.03 · Status code families — expanded explanation

## At a glance

Every HTTP response carries a three-digit **status code** whose first digit is the family, and
clients are expected to branch on the family first and the exact code second. The families are
a routing contract for error handling: 2xx means the request succeeded, 3xx means *go elsewhere
or use your cache*, 4xx means *the caller is at fault*, 5xx means *the server is at fault*.

Five things worth carrying away:

1. **Branch on class first (`Math.floor(code/100)`), exact code second.** Single-code handling
   without class awareness produces the canonical failure: a blanket `catch` reporting a 409
   conflict as a crash.
2. **`fetch()` rejects only on network failure, never on status.** A 404 is a *resolved*
   response; checking `response.ok` (200–299) is application duty.
3. **4xx = fix the request; 5xx = the server's problem.** Retry policy differs fundamentally:
   retrying a 422 will never help; retrying a 503 with backoff might.
4. **1xx is not a final answer.** Interim responses (100 Continue, 103 Early Hints) precede the
   real status; tools and clients must keep reading.
5. **3xx is not an error class** and **304 is not a failure** — each is handled by machinery
   (redirect following, cache serving) before application code sees a problem.

---

## 1. What it is: the five families

| Family | Range | Meaning | Client default posture |
|---|---|---|---|
| **1xx Informational** | 100–199 | Interim progress; a final response follows | keep waiting; handle 103 by acting on hints |
| **2xx Success** | 200–299 | Request understood and fulfilled | use the body; `response.ok === true` |
| **3xx Redirection** | 300–399 | Further action (usually: re-request at `Location`) or use cached copy | follow (or browser/cache machinery acts) |
| **4xx Client error** | 400–499 | Request fault: syntax, auth, missing, conflict, validation, limits | do not blind-retry identical request; surface specific code |
| **5xx Server error** | 500–599 | Server fault: bug, bad upstream, overload, timeout | report with request ID; retry transient subclass with backoff |

Within-family specifics are contracts of their own and live in Part D (`WEB.02.04`); this entry
owns the class-level decision procedure most code actually needs.

---

## 2. Handling law by family

**2xx — success is a family, not a code.** 200 (generic success with body), 201 (created),
202 (accepted for async processing), 204 (success, deliberately no body) are all `ok`.
Read-the-body code must tolerate 204's empty body rather than blindly `JSON.parse` (Part D).

**3xx — machinery, not mistakes.** Browsers follow redirects transparently (web-section Part F);
programmatic clients do the same by default. 304 surfaces to *cache-aware* handling, not error
UI. Treating any 3xx as failure breaks navigation and every conditional request (Part F hereafter
`WEB.02.06`).

**4xx — caller fault, precisely typed.** The exact code tells the UI its next move: re-authenticate
(401), show forbidden (403), offer recovery (404), merge-and-resubmit (409), highlight fields
(422), back off (429). "Fix the request" includes *fixing credentials and content*, which is why
identical retries are futile except for genuinely transient 408 (timeout) and 429/503-style
backpressure — and then only with delay and jitter.

**5xx — server fault, usually opaque by design.** 500 (our bug, generic), 502 (bad upstream
response), 503 (unavailable/overloaded/maintenance), 504 (upstream timeout). Retry policy:
backoff-and-retry is rational for 502/503/504 on idempotent operations (Part A); for 500 it
mostly replays the same bug — cap attempts, then fail with a request/correlation ID for support.
Never echo 5xx internals to users (`WEB.02.09` security rule).

**1xx — read on.** 100 Continue negotiates large uploads; **103 Early Hints** delivers preload
hints before the final response exists (`WEB.07.05`). A client that treats the first status line
it sees as final will misread every streaming/Early-Hints exchange.

---

## 3. The canonical failure, anatomised

> "Blanket `catch` reports a 409 as a crash."

```javascript
// ✗ one bucket for every failure: conflict shown as outage, re-auth never triggered
try {
  await api.createOrder(payload);
} catch (e) {
  showToast("Something went wrong");   // 409, 401, 422 all land here, indistinguishable
}
```

The repair is structural, and it is this entry's whole point:

```javascript
const res = await fetch(url, options);        // rejects ONLY on network failure
if (res.ok) return handleSuccess(res);        // 2xx family
switch (Math.floor(res.status / 100)) {
  case 4: return handleClientError(res.status, await res.json()); // specific code → Part D/I
  case 5: return handleServerError(res.status);                   // report + bounded retry
  default: return handleUnexpected(res.status);                   // 3xx surfacing, 1xx leftovers
}
```

Note what changed: network rejection, HTTP error status, and success are **three different
channels**, and conflating the first two is the root defect — `fetch` resolving with a 500 is
normal operation, not an exception.

---

## 4. Observability by family

- **Logging/alerting:** 4xx volume is usually a *client-behaviour* signal (bad deploy of the
  frontend, broken contract, auth misconfig); 5xx rate is a *service-health* signal. Alerting
  pages on 5xx rate, dashboards trend 4xx by code — a single "error rate" mixing both hides
  both stories.
- **SLOs/error budgets** are defined on 5xx (and specific 4xx like 429 abuse). A 404 spike
  after a route rename is a Part F (redirect) problem wearing a 4xx costume.
- **Unknown/private codes** (`520` CDN inventions, vendor `5xx` extensions): branch by class,
  log the exact code, never whitelist-branch the whole experience on an unrecognised number.

---

## 5. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Conflict (409) displayed as crash/outage | Catch-all error handling (§3) | Branch family → code; route 409 to merge UI (Part D) |
| App hangs/retries forever on bad input | Retrying 4xx deterministically | Retry only transient classes/codes with backoff; 4xx (except 408/429 policy) fails fast |
| 404 treated as network failure, offline UX triggered | `fetch` resolved, app checked only rejection | Check `res.ok`/status explicitly; 404 is a resolved answer |
| Crash on 204 success | Body parser assumes JSON always present | 204 ⇒ empty-body path (Part D) |
| Redirect counted as error in metrics | 3xx logged in the error bucket | Separate classes in logging (§4); browsers usually consume 3xx invisibly anyway |
| Retry loop amplifies outage | Blind retry of 5xx at full rate from every client | Bounded attempts, exponential backoff + jitter, respect `Retry-After` (Part D) |

---

## 6. Diagnostics

- First question for any failed call is never "what does the UI say" but **"what class, then
  what code"** — both visible in DevTools' Status column (Part D of web-section) before any body reading.
- `curl -s -o /dev/null -w "%{http_code}\n"` gives the code alone for shell triage; `-I` adds headers.
- Dashboards: split error rate into 4xx-by-code and 5xx-total before paging anyone.

---

## 7. Do / Don't

**Do**

- Branch family first, exact code second; keep network-rejection, HTTP-status, and success as three channels.
- Define retry policy per family/code: 4xx fail fast (except policy exceptions), 5xx bounded backoff on idempotent work.
- Log by class; alert on 5xx rate; trend 4xx by code.
- Treat 3xx as machinery, 304 as cache success, 1xx as *keep reading*.

**Don't**

- Collapse all failures into one toast/`catch` (`WEB.02.04`, `WEB.02.09`).
- Branch on the reason phrase (`"Not Found"` text) — branch on the number.
- Retry deterministic 4xx, or retry anything unbounded.
- Assume a resolved `fetch` promise means the call succeeded.

---

## Sources

- RFC 9110 — HTTP Semantics, §15 Status Codes (class definitions and handling expectations)
- MDN, *HTTP response status codes* and *Response.ok* (family table, fetch semantics)
- web.dev, *Core Web Vitals* family/observability guidance (5xx SLO framing, cross-ref `PERF §1`)

---


# WEB.02.04 · Common codes as contract — expanded explanation

## At a glance

Status families (Part C) tell the client *whose fault* a failure is. Specific codes tell it
**what to do next** — and users experience that next action as either a working product
(re-login prompt, field highlight, friendly conflict dialog) or a generic toast. This entry is
the code-by-code UI contract for the codes a frontend will actually meet.

Five things worth carrying away:

1. **201 + `Location` is the create contract**; **204 means success with deliberately no body**
   — parsers must tolerate empty.
2. **401 means authenticate; 403 means authorised-not-permitted.** Swapping them creates
   infinite login loops or wrong recovery prompts.
3. **409 conflict and 422 validation are data problems with data-shaped fixes** (merge UI,
   field errors) — never generic failure.
4. **429 and 503 carry `Retry-After`** — the server's own backoff instruction; honour it.
5. **304 is cache machinery succeeding**, and **200-with-error-envelope is an anti-pattern**
   that breaks monitoring, caches, and `response.ok` logic at once.

---

## 1. Success codes (2xx) as contract

| Code | Contract | Client handling |
|---|---|---|
| **200 OK** | Generic success; body is the representation/result | parse body per `Content-Type` |
| **201 Created** | A resource was created; **`Location` header gives its URL** | navigate/fetch `Location`; do not guess the new ID from the body alone if `Location` present |
| **202 Accepted** | Accepted for *asynchronous* processing; result not ready | poll status endpoint / await webhook; do not render result fields yet |
| **204 No Content** | Success, **no body by definition** (typical DELETE/update-ack) | skip parsing entirely; `res.json()` on 204 throws — guard it |

The 201/`Location` pairing is the create-side mirror of the redirect entry: the new resource's
canonical URL belongs in a header (machine-stable), the body carries the representation.
Clients that ignore `Location` and scrape IDs from bodies break whenever the body shape changes.

**Anti-pattern: 200 + `{success:false, error:"…"}`.** It defeats `response.ok`, misleads
caches/CDNs (a cacheable 200 may cache an error), breaks monitoring by class (Part C §4), and
forces every consumer to parse an envelope to learn what the status line was for. Errors belong
in error statuses with the Part I body contract.

---

## 2. Client-error codes (4xx) as UI contract

| Code | Meaning | Required UI behaviour |
|---|---|---|
| **400 Bad Request** | Malformed request syntax/shape — the generic caller fault | Show error (with Part I `code`); if a specific validation code exists, it should have been 422 |
| **401 Unauthorized** | Authentication required or credentials invalid. Despite the name: *unauthenticated*. Normally carries `WWW-Authenticate` | **Re-auth flow**: redirect to login / refresh token once, then retry original intent |
| **403 Forbidden** | Authenticated but **not permitted** for this resource/action | Show forbidden state; do **not** loop to login — logging in again changes nothing |
| **404 Not Found** | Resource (or route) does not exist at this URL | Missing-state UI; offer recovery/search; distinguish from 403 only when safe to reveal existence |
| **405 Method Not Allowed** | URL exists; method does not. Carries `Allow` header listing permitted methods | Client bug: fix the call; surface `Allow` in logs, not to users |
| **409 Conflict** | State conflict: duplicate, or version clash (optimistic concurrency, Part F) | Conflict UI: re-fetch current state, offer merge/retry-with-fresh-version; never silent overwrite |
| **410 Gone** | Resource permanently deleted (404 with finality) | Treat as removed-forever (clear cached links); optionally sunset messaging |
| **412 Precondition Failed** | A conditional header (`If-Match` etc.) evaluated false (Part F) | Re-fetch, re-apply intent against current ETag |
| **415 Unsupported Media Type** | Request `Content-Type` not accepted by endpoint | Fix request header/body pairing (Part D of web-section §2) |
| **422 Unprocessable Entity** | Syntactically valid, semantically invalid: **field validation errors** | Highlight fields from error body (Part I); preserve user input |
| **429 Too Many Requests** | Rate limited; carries `Retry-After` (seconds or date) | Back off per `Retry-After`; queue/retry with jitter; never hammer |
| **408 Request Timeout** | Client-to-server timeout (rare at app layer) | Idempotent-only retry (Part A) |

Two distinctions cause the most product bugs:

- **401 vs 403.** 401 says "we don't know who you are (or it expired)"; 403 says "we know, and
  the answer is no." A login redirect on 403 loops forever (fresh session, same refusal); a
  forbidden page on 401 strands an expired session with no path back in. Gate the login redirect
  on 401 only.
- **400 vs 422.** Reserve 400 for unparseable/malformed; use 422 when JSON parses but values
  fail domain validation, with per-field errors. Clients can only highlight fields if the codes
  (and Part I body) keep the distinction.

---

## 3. Server-error codes (5xx) as contract

| Code | Meaning | Client posture |
|---|---|---|
| **500 Internal Server Error** | Generic server bug; deliberately opaque | Fail with support/request ID; bounded retry only if transient suspected |
| **502 Bad Gateway** | Proxy/LB received invalid response from upstream | Transient-class: backoff retry (idempotent), check deploy/upstream health |
| **503 Service Unavailable** | Overload or maintenance; often with `Retry-After` | Honour `Retry-After`; show maintenance state; bounded retry |
| **504 Gateway Timeout** | Upstream did not answer in the gateway's window | Transient-class: backoff retry; server-side timeout budget is the fix (`SEC`/`PERF` cross-ref) |

All 5xx bodies reaching users should be the generic, leak-free shape of Part I: stable code,
safe message, request ID. Stack traces and SQL errors are for server logs (`WEB.02.09`).

---

## 4. The two special citizens: 304 and 3xx handling

- **304 Not Modified** is listed among "common codes" because clients meet it constantly — but
  it is **conditional-request machinery succeeding** (Part F), not an error and not a redirect
  to follow. In browser-managed cache flows it rarely reaches application code at all; in
  manual `fetch` with `If-None-Match` it arrives with `ok === false` (not 2xx) and **no body** —
  the correct handling is "use the cached representation", which must be coded deliberately,
  not via the generic error branch.
- **301/302/307/308** are completed by browser/`fetch` following machinery (web-section Part F)
  and surface to applications mainly as final-URL changes (`response.url`), method rewrites, or
  redirect-limit failures — never as error toasts.

---

## 5. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Every failure becomes a generic toast (canonical failure) | One error path for all codes | Map Part D table → handling; body contract Part I carries detail |
| Login loop after session expiry or permission change | 403 treated as 401 (re-login changes identity, not permission) | 401 → re-auth; 403 → forbidden UI (§2) |
| Duplicate submit after conflict | 409 shown as crash; user re-submits blindly, or client auto-retries | Conflict UI with re-fetch/merge; idempotency key (Part H) |
| Form loses typed input on validation error | 422 collapsed into generic failure; page state reset | Preserve input; render field errors from body (Part I) |
| Client hammers rate limiter | 429 retried immediately, `Retry-After` ignored | Honour `Retry-After`; exponential backoff + jitter |
| `JSON.parse` throws on successful DELETE | 204 empty body parsed as JSON (§1) | Empty-body branch for 204 |
| Monitoring blind to real errors | 200 + `{success:false}` envelope (§1) | Real error statuses + Part I contract |

---

## 6. Diagnostics

Read in order for any failed call: **status → `Location`/`Retry-After`/`Allow` headers →
error body (Part I) → timing class**. The code selects the runbook; the body fills in fields;
the headers set the clock. If the code and body disagree (e.g. 200 with error envelope), trust
the code and file the contract bug.

---

## 7. Do / Don't

**Do**

- Implement the table: 201+`Location`, 204-empty, 401→re-auth, 403→forbidden, 409→merge, 422→fields, 429/503→`Retry-After`.
- Treat 304 as cache success in manual conditional flows.
- Return real error statuses with Part I bodies; never 200-enveloped errors.

**Don't**

- Collapse codes into one toast, one retry, or one redirect.
- Loop login on 403; strand expired sessions on 401.
- Auto-retry 409/422 identical payloads.
- Parse bodies on 204/304.

---

## Sources

- RFC 9110 — HTTP Semantics, §15.3–15.6 (status definitions, `Location`/`Allow`/`Retry-After` contracts)
- MDN, *HTTP response status codes* (client-handling guidance per code)
- Cloudflare/Google web.dev rate-limiting guidance (429/`Retry-After` client behaviour)

---


# WEB.02.05 · Content negotiation — expanded explanation

## At a glance

One URL can have several **representations** — HTML for a browser navigation, JSON for an API
client, an image format the device supports, different languages. **Content negotiation** is
the mechanism by which client and server agree which representation a request gets, primarily
via the request's `Accept*` headers and the server's answer (including `406` when agreement is
impossible, and `Vary` so caches never mix the variants up).

Five things worth carrying away:

1. **`Accept` is a preference list with weights (`q` values), not a single demand** — wildcards
   and specificity rules decide ties.
2. **Negotiation happens in both directions:** request-side (`Accept`, `Accept-Language`,
   `Accept-Encoding`) selects the response; response-side (`Content-Type`, `Content-Language`)
   declares what was selected.
3. **`406 Not Acceptable` means "I cannot produce any representation you accept"** — distinct
   from `415` (your request body type is unsupported, Part D).
4. **`Vary` is the cache contract for negotiation:** without it, a CDN happily serves the JSON
   variant to a browser navigation (canonical failure).
5. Negotiate on **declared headers and capabilities**, never on user-agent sniffing.

---

## 1. What it is: one URL, many representations

```
GET /report HTTP/1.1
Accept: text/html

        ┌─► 200 text/html        (browser navigation)
Server ─┤
        └─► 200 application/json (same URL, Accept: application/json)
```

The resource (`/report`) is singular; its **representations** differ by format, language,
encoding/compression, and device class. Negotiation chooses among them at request time:

| Mechanism | Client header | Server answer | Common axis |
|---|---|---|---|
| Media type | `Accept: application/json` | `Content-Type` | JSON vs HTML vs XML vs image formats |
| Language | `Accept-Language: en-GB,en;q=0.8` | `Content-Language: en-GB` | locale variants |
| Encoding | `Accept-Encoding: gzip, br` | `Content-Encoding: br` | compression (`WEB.07.02`) |
| Charset (legacy) | `Accept-Charset` | `Content-Type: …; charset=` | largely superseded by UTF-8-everywhere (`WEB.08.01`) |

Two negotiation modes exist: **server-driven** (client states preferences, server picks — the
web default above) and **agent-driven** (server returns a choice list, e.g. 300). Transparent
negotiation via shared caches is the third, realised through `Vary` (§3).

---

## 2. `Accept` mechanics

`Accept` is a comma-separated list of **media ranges** with optional quality weights:

```
Accept: text/html, application/xhtml+xml, application/xml;q=0.9, image/avif,image/webp,*/*;q=0.8
```

Rules that decide real outcomes:

- **Specificity beats order:** `text/html` beats `text/*` beats `*/*` for a given candidate,
  regardless of position.
- **`q` weight breaks ties:** higher q wins among equally specific matches; `q=0` means
  *explicitly unacceptable* — a server must not send that type even as last resort.
- **Parameters refine:** `text/html;level=1`, charset/level params on media ranges further
  constrain matches before q is consulted.
- **Defaults implied:** `Accept: */*` (curl's default is `*/*`) means "anything you have" —
  servers answering curl with JSON while answering browsers with HTML are usually just
  honouring different wildcards, not misbehaving.

Image negotiation is the everyday frontend case: browsers send
`Accept: image/avif,image/webp,image/png,…` and CDNs/servers pick the first format they can
produce — pure server-driven negotiation, typically behind a CDN keyed on that header (`Vary: Accept`).

Language negotiation mirrors it with `Accept-Language` quality lists; correct servers fall back
through the list (`fr-CA → fr → default`) rather than 406-ing on the first miss, and declare the
chosen variant in `Content-Language`.

---

## 3. `406`, `415`, and `Vary`: the server's three duties

| Signal | Meaning | When to emit |
|---|---|---|
| **406 Not Acceptable** | No available representation satisfies the request's `Accept*` constraints | Client demands only `application/xml`, server offers only JSON/HTML |
| **415 Unsupported Media Type** | The *request body's* `Content-Type` is not understood | Client POSTs XML to a JSON-only endpoint (Part D) |
| **`Vary: Accept, Accept-Language`** | Response depends on those request headers — caches must key/store variants separately | Every negotiated response that a cache might store (`WEB.03.04`) |

The canonical failure — *JSON served for an `Accept: text/html` navigation* — is almost always
one of:

1. Server ignores `Accept` entirely (always returns its favourite representation), or
2. Server negotiates correctly but omits `Vary`, so a shared cache stores the API client's
   JSON under the URL and serves it to the next browser navigation (cache poisoning by omission).

Avoid `Vary: *` on CDN-served content: it disables shared caching entirely. List the actual
axes (`Accept-Encoding` is usually handled by the CDN compression layer without poisoning).

---

## 4. API versioning note (negotiation's sharpest edge)

Media-type versioning (`Accept: application/vnd.example.v2+json`) uses negotiation to select
API contracts — legitimate, but it couples cache keys, client headers, and deprecation windows
to one header. URL-path versioning (`/v2/…`) trades that coupling for explicit, cache-friendly
URLs. This entry owns the mechanism; the selection is a framework/product decision (`FW §8`,
`DATA §3`). Whichever is chosen: **unknown versions must fail loudly (406/404 per contract),
never silently down-serve the newest representation.**

---

## 5. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| JSON delivered to a browser navigation (canonical failure) | Server ignores `Accept`, or cache poisoned by missing `Vary` (§3) | Honour `Accept`; emit `Vary: Accept[, Accept-Language]` on negotiated responses |
| Mobile receives desktop variant (or reverse) | Variant selected by User-Agent instead of negotiate/cache-key design | Negotiate explicitly; key caches on the true axis; declare it in `Vary` |
| 406 on requests the server could obviously satisfy | Wildcard/q logic inverted, or `q=0` mishandled (§2) | Implement specificity→q ordering; test with curl matrices |
| Wrong language served to all users | `Accept-Language` ignored; default stored in cache without `Vary` | Negotiate language, fall back through list, `Vary: Accept-Language` |
| API silently serves v2 to v1 clients | Version media type ignored/down-served (§4) | Fail loudly on unsupported version; never guess |
| Image format mismatch (HEIC to old browser) | `Accept` image list ignored; hardcoded format served | Honour `Accept: image/…` order at CDN/origin |

---

## 6. Diagnostics

```bash
# What each client profile actually receives:
curl -I -H "Accept: text/html"        https://example.com/report
curl -I -H "Accept: application/json" https://example.com/report
curl -I -H "Accept: image/avif,image/webp" https://example.com/hero.jpg
# Read back: Content-Type (chosen), Vary (cache axes), Content-Language
```

Request-side check in DevTools: Request Headers → `Accept` as *actually sent by this client*
(browsers rewrite it per context — navigation, fetch, subresource — which is the negotiation
input, not the `fetch()` call the developer imagined).

---

## 7. Do / Don't

**Do**

- Send explicit `Accept` from programmatic clients (`application/json`); declare response handling from `Content-Type`, not assumptions.
- Emit correct `Content-Type`/`Content-Language` and `Vary` on every negotiated response.
- Return 406 when no representation satisfies the client; 415 when the request body type is unsupported.
- Fall back gracefully through language lists; negotiate capabilities, not identities.

**Don't**

- Sniff User-Agent to decide representation when `Accept*` headers state the capability directly.
- Serve one favourite representation regardless of `Accept`.
- Cache negotiated variants without `Vary` (or with `Vary: *` on shared caches).
- Silently down-serve a different API version than negotiated.

---

## Sources

- RFC 9110 — HTTP Semantics, §12 Content negotiation (`Accept*`, quality values, 406)
- MDN, *Content negotiation* and *Accept* header reference (media ranges, image/language axes)
- RFC 9110 §12.5 / `Vary` semantics cross-ref `WEB.03.04`

---


# WEB.02.06 · Conditional requests — expanded explanation

## At a glance

A conditional request attaches a **precondition** to a normal request: *"only do the usual
thing if this validator still matches."* For reads, the payoff is a bodyless **304 Not
Modified** when the client's cached copy is still current. For writes, the same machinery
becomes optimistic concurrency: fail with **412** rather than silently overwriting someone
else's update.

Five things worth carrying away:

1. **Validators are fingerprints**: `ETag` (strong or weak) and `Last-Modified`, issued by the
   server on every cacheable response (`WEB.03.03`).
2. **`If-None-Match` + `If-Modified-Since`** are the read-side pair; a true precondition on
   GET/HEAD answers **304 with no body** — the canonical failure is re-sending the full payload
   on every poll because validators are missing or ignored.
3. **`If-Match` on writes is optimistic locking**: two editors, one ETag; the second write
   gets 412 instead of clobbering the first.
4. **304 is success machinery, not an error** (Part D §4) — application code must treat it as
   "use your cached copy," never as a failure toast.
5. **A validator that does not change when content changes is worse than none**: it manufactures
   stale-but-trusted data indefinitely.

---

## 1. What it is: validators

Servers attach fingerprints to cacheable representations:

| Validator | Form | Strength | Granularity |
|---|---|---|---|
| `ETag: "v42"` | strong entity tag | exact byte identity | unlimited precision |
| `ETag: W/"v42"` | weak entity tag | semantic equivalence (bytes may differ) | unlimited precision |
| `Last-Modified: Wed, 21 Oct 2026 07:28:00 GMT` | modification timestamp | approximate time of last change | **1-second resolution** |

Rules:

- **Strong vs weak matters operationally:** only strong tags may be used for byte-range
  preconditions (`If-Range`, Part G) and for `If-Match` writes where byte identity is the point.
  Weak tags suit representation-level cache validation.
- **ETag beats Last-Modified** when both present: clocks skew, granularity loses within-second
  updates, and bulk imports share timestamps. Prefer ETag; send `Last-Modified` as a courtesy
  for ancient clients.
- **The validator must be a function of the representation.** Any change to the bytes (or to
  semantically relevant headers) must change the tag. A stable tag over changing content is the
  canonical staleness factory (see failure catalogue).

---

## 2. The read-side pair (where 304 comes from)

```
First request:   GET /api/report            ──► 200 + ETag: "v42" + body
Poll tick:       GET /api/report
                 If-None-Match: "v42"      ──► 304 Not Modified, no body
```

| Request header | Client sends | Server evaluates | On match | On mismatch |
|---|---|---|---|---|
| `If-None-Match: "v42"` (or `*`) | tag(s) it holds | current tag equal? | **304** (GET/HEAD); **412** (other methods) | proceed normally (200 + body) |
| `If-Modified-Since: <date>` | time it holds | modified after date? | **304** | 200 + body |

Negotiation interplay: conditional evaluation happens **after** content negotiation selects the
representation (Part E) — each variant has its own validators, and `Vary` keeps them apart in
caches. Conditional headers on a request for the wrong variant validate the wrong fingerprint.

Polling economics (the canonical failure's arithmetic): a dashboard polling every 5 s with
validators spends headers-only responses on unchanged ticks; without them it re-downloads the
full payload 17,280 times a day — bandwidth, parse cost, and server render cost all multiplied
by a precondition that costs one header.

---

## 3. The write-side pair (optimistic concurrency)

| Request header | Intent | Failure answer |
|---|---|---|
| `If-Match: "v42"` | "Apply only if resource is still exactly the version I read" | **412 Precondition Failed** → re-fetch and re-apply |
| `If-None-Match: *` on PUT/POST-create | "Create only if it does not exist" (create-if-absent) | **412** if it now exists |
| `If-Unmodified-Since: <date>` | weak/time-based variant of `If-Match` | 412 |

This is how two simultaneous editors are prevented from losing each other's work: both read
`ETag "v42"`; first writer's PUT with `If-Match: "v42"` succeeds and mints `"v43"`; second
writer's stale `If-Match: "v42"` fails 412 — no overwrite, and the client re-reads and merges
(the 409-class UX of Part D, with a precise mechanism). Servers that ignore conditional headers
on writes offer no such protection regardless of what clients send.

Precondition evaluation order (for endpoints accepting several): `If-Match` → `If-Unmodified-Since`
→ `If-None-Match` → `If-Modified-Since` (last two only when `If-Match`/`If-Unmodified-Since`
absent) → `If-Range`. Implementations should follow RFC 9110 §13 rather than inventing an order —
the 304-vs-412 outcome depends on it.

---

## 4. What a 304 response contains (and client duties)

A 304 carries **no body** but should refresh the stored response's headers: `ETag`,
`Cache-Control`, `Content-Location`, `Date`, `Expires`, `Vary` — the cache merges them into the
stored entry, extending freshness without re-downloading. Client duties:

- **Browsers/caches do this automatically** for managed caching; the stored body is served as
  the 200-equivalent. Application fetch code in managed flows rarely sees 304 at all.
- **Manual `fetch` with hand-sent `If-None-Match`** *does* surface 304 to code (`ok === false`,
  empty body). Handling it as an error is a self-inflicted bug (Part D §4): branch 304 → use
  in-memory cached representation.
- **Programmatic pollers** should send validators every tick and treat 304 as the expected
  no-change outcome, not as failure or empty data.

---

## 5. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Full payload re-sent every poll (canonical failure) | No `ETag` issued, or client never echoes it back | Issue strong ETags on cacheable reads; clients send `If-None-Match` on every revalidation |
| Users see stale data indefinitely despite origin fix | Stable ETag over changing content (§1) — or CDN key includes a changing validator | Make tag a true function of bytes/version; purge on deploy |
| Rapid successive updates sometimes missed | `Last-Modified` 1-second granularity + clock skew | Prefer ETag; use timestamps only as fallback |
| Concurrent edits overwrite each other | Writes ignore `If-Match`; last writer wins silently | Require/accept `If-Match` on updates; 412 → merge UX (Part D) |
| 304 shown to users as error toast | Manual conditional fetch routed through generic error branch (§4) | Explicit 304 branch → cached representation |
| Range resumes corrupt file after update | `If-Range` with weak/stale validator ignored | Strong ETag in `If-Range` (Part G); mismatch must fall back to 200 full |

---

## 6. Diagnostics

```bash
# Learn the validator, then ask conditionally:
curl -I https://api.example.com/report
#   etag: "v42"   cache-control: max-age=0, must-revalidate
curl -I -H 'If-None-Match: "v42"' https://api.example.com/report
#   expect: HTTP/2 304, no body. A 200 here means the tag moved (or was never honoured).

# Polling cost proof: headers-only vs full body
curl -s -o /dev/null -w "%{http_code} size=%{size_download}\n" -H 'If-None-Match: "v42"' https://api.example.com/report
```

Browser side: DevTools shows `304 (Not Modified)` rows with `(disk cache)`/`(memory cache)`
annotations; a poll loop emitting 200s with identical bodies is the visual signature of missing
validators. For method tracing, note its Preconditions tab is not needed — the request Headers
tab lists `If-*` exactly as sent.

---

## 7. Do / Don't

**Do**

- Issue strong ETags as a true function of representation bytes/version on every cacheable read.
- Send `If-None-Match` on revalidation and polling; send `If-Match` on guarded writes.
- Handle 304 as cache-success in code; merge refreshed headers mentally (browser does it for you).
- Evaluate negotiation first, then preconditions, in RFC order.

**Don't**

- Mint constant ETags (`"v1"` forever) or timestamps with sub-second changes under a 1 s header.
- Ignore conditional headers on writes and then blame clients for lost updates.
- Treat 304 as an error status in application branching.
- Use weak tags where byte identity is required (`If-Range`, strict `If-Match`).

---

## Sources

- RFC 9110 — HTTP Semantics, §13 Conditional Requests (preconditions, evaluation order, 304/412)
- RFC 9111 — HTTP Caching, validation and stored-response merging on 304
- MDN, *Conditional requests* and *ETag* (browser fetch visibility of 304)

---


# WEB.02.07 · Range requests — expanded explanation

## At a glance

A range request asks for **part** of a representation instead of all of it, enabling media
seeking, resumable downloads, and partial previews. The client sends `Range: bytes=start-end`;
a server that honours it answers **206 Partial Content** with exactly those bytes and a
`Content-Range` receipt. A server that cannot or will not honour it answers **200 with the full
body** — which is legal, and clients must handle it.

Five things worth carrying away:

1. **Byte ranges are inclusive:** `bytes=0-99` is 100 bytes. Off-by-one is the classic bug.
2. **206 + `Content-Range: bytes <start>-<end>/<total>`** is the proof of partial service;
   **`Accept-Ranges: bytes`** on 200s advertises support for future range requests.
3. **`416` means the range is unsatisfiable** (start beyond end of file) and reports the true
   size via `Content-Range: bytes */<total>`.
4. **`If-Range` (strong ETag or date) pins a resume/seek to one version**: mismatch discards
   the range and returns the full current representation — mixing bytes from two versions is
   corruption.
5. Ignoring `Range` is always conformant (200 full body). The canonical failure — *video cannot
   scrub* — is a server/CDN that never advertises or honours ranges its media clients require.

---

## 1. What it is: asking for a slice

```
GET /movie.mp4 HTTP/2
Range: bytes=1000000-1999999

HTTP/2 206 Partial Content
Accept-Ranges: bytes
Content-Range: bytes 1000000-1999999/52428800
Content-Length: 1000000

<999,999… those bytes only>
```

Range grammar (`Range: bytes=<range-set>`):

| Form | Meaning |
|---|---|
| `bytes=0-499` | first 500 bytes (indices 0…499 inclusive) |
| `bytes=500-` | from byte 500 to end |
| `bytes=-500` | **suffix**: last 500 bytes |
| `bytes=0-99, 200-299` | multi-range: server may answer `multipart/byteranges` (rarely used by browsers; most clients send single ranges) |

Units other than `bytes` exist nominally; in practice `bytes` is the web's range language, and
unknown units are ignored (full 200).

---

## 2. Responses: 206, 200, 416

| Response | Meaning | Client handling |
|---|---|---|
| **206 Partial Content** | Requested slice served; `Content-Range` receipts start/end/total | append/insert slice at offset; seek position advances |
| **200 OK (full body)** | Range ignored or unsupported — always legal | treat as complete representation; do not append to a partial buffer |
| **416 Range Not Satisfiable** | Start beyond end, or malformed overlap; `Content-Range: bytes */<total>` reports true size | reset buffer, re-request from 0 (or accept EOF if total matches expectation) |

Details that bite:

- **`Content-Range` total may be `*`** when length is unknown (streamed/generating responses);
  seekable media needs a known total, which is one reason static-file-plus-CDN serving beats
  app-generated streaming for video.
- **End beyond EOF is clamped**, not an error: `bytes=9999900-` on a 10,000,000-byte file
  serves to the end with 206. Only a **start** beyond EOF (or inverted range) is 416.
- **Multi-range responses** are `multipart/byteranges` with per-part `Content-Range` headers —
  correct but almost unsupported by media stacks; send single ranges from web clients.
- **HEAD with Range** returns the 206 headers without bytes — used by players/probes to learn
  total size and range support cheaply.

---

## 3. `If-Range`: the version pin

Combining ranges with mutation is the corruption case: download resumes at byte 1,000,000
while the origin file changed underneath, splicing two versions into one invalid file.
`If-Range` prevents it (precondition machinery of Part F):

```
Range: bytes=1000000-
If-Range: "v42"        ← strong ETag (or Last-Modified date)

Match    → 206, continue the same version
Mismatch → 200, full current representation (discard the partial buffer)
```

Rules: strong ETag only for byte-exact pinning (weak tags are insufficient, Part F §1); date
form pin is weaker (1 s granularity); servers must evaluate the precondition *before* slicing.

---

## 4. What ranges enable (and their limits)

| Use case | How ranges unlock it | Limit |
|---|---|---|
| **Media seeking/scrubbing** (canonical failure's fix) | Player requests `bytes=<position>-`, server/CDN slices the file | Player still needs fast startup; adaptive streaming (HLS/DASH segments) is the production answer for long-form video (`EMG §4`) |
| **Resumable downloads** | Resume from last received byte after interruption | Requires stable file + `If-Range` discipline (§3) |
| **Parallel chunked download** | Independent ranges fetched concurrently and assembled | Assembly/version-pin complexity; mostly download-manager territory |
| **Partial preview** (PDF first pages, archive heads) | Fetch head slice for instant preview | Parsing formats must tolerate truncation by design |

Non-uses: ranges are a **representation-slicing** mechanism, not pagination. `Range` on a JSON
collection endpoint does not paginate records (byte offsets are not item offsets); APIs paginate
with query parameters (`DATA §2`). Range support on dynamic, non-deterministic responses
(generated reports) is usually meaningless — there is no stable byte identity to slice.

---

## 5. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Video cannot scrub/seek until fully downloaded (canonical failure) | Server/CDN never honours ranges: no `Accept-Ranges`, always 200 full | Enable range support at origin/CDN static serving; verify with curl (§6) |
| Player stalls at seek point with 416 spam | Start computed past EOF after file replacement, or inclusive-end off-by-one (§1–2) | Clamp to `Content-Range` total; recompute offsets inclusively |
| Resumed download corrupt | File changed mid-resume without `If-Range` (§3) | Send strong-ETag `If-Range`; on 200 discard partial buffer |
| Client treats 200-full as a slice and corrupts playback | Ignoring the legal 200 fallback (§2) | Branch on status: 206 append, 200 replace |
| Range works in curl, fails in browser media element | CDN strips/ignores `Range` for the media content-type, or range support only on origin path | Test through the serving CDN path; align cache rules for media |

---

## 6. Diagnostics

```bash
# Does this origin honour ranges at all?
curl -I -H "Range: bytes=0-99" https://cdn.example.com/movie.mp4
# Expect: 206 · Content-Range: bytes 0-99/<total> · Accept-Ranges: bytes

# Past-EOF behaviour and true size:
curl -I -H "Range: bytes=999999999-" https://cdn.example.com/movie.mp4
# Expect: 416 · Content-Range: bytes */<total>

# Version pin:
curl -I -H "Range: bytes=1000-" -H 'If-Range: "stale-etag"' https://cdn.example.com/movie.mp4
# Expect mismatch → 200 full body
```

Browser media debugging: scrub the timeline and watch Network — each seek is a visible
`Range:` request header and a 206 row; absent rows mean the player is working from a fully
buffered 200 (the canonical failure in action).

---

## 7. Do / Don't

**Do**

- Serve static/media bytes with `Accept-Ranges: bytes` and correct 206/`Content-Range`.
- Send single ranges from web clients; clamp offsets inclusively; handle 200-full and 416 explicitly.
- Pin resumes/seeks with strong-ETag `If-Range`.
- Put long-form video on segmented streaming (HLS/DASH) rather than raw-file ranges.

**Don't**

- Treat ranges as record pagination for APIs.
- Append a 200 full body onto a partial buffer.
- Slice representations whose bytes are not stable (generated-per-request bodies).
- Assume range support at origin implies range support through every CDN rule in front of it.

---

## Sources

- RFC 9110 — HTTP Semantics, §14 Range requests (206/416, `If-Range`, multi-range)
- MDN, *Range requests* and media-range handling (browser player behaviour)
- MDN, *`<video>`* seeking notes (player range patterns, cross-ref `EMG §4`)

---


# WEB.02.08 · Idempotency keys — expanded explanation

## At a glance

An idempotency key is a **client-generated unique token attached to one logical operation**,
sent as the `Idempotency-Key` header. The server records the key with the operation's outcome;
if the same key arrives again — retry, double-click, timeout replay — the server returns the
**recorded result without executing again**. It is the mechanism that makes Part A's unsafe
writes (POST/PATCH) safe to retry, and the direct fix for the canonical failure: duplicate
charge on user double-click plus retry.

Five things worth carrying away:

1. **One key per logical operation, reused across all its retries.** Regenerating per attempt
   defeats the mechanism entirely (§2).
2. **Replay returns the stored response** — same status, same body, same created resource —
   not a fresh execution and not an error.
3. **The claim must be atomic.** Two simultaneous requests with a new key must collapse into
   one execution; uniqueness enforced by storage constraint, not by check-then-act code.
4. **Same key + different payload is a conflict**, never a replay of the wrong result.
5. Keys need **scope** (per operation type + authenticated user) and **expiry** (typical
   retention ~24 h–days) — and the response must survive in storage long enough for realistic
   retry windows.

---

## 1. What it is: the header contract

```
POST /api/orders HTTP/2
Idempotency-Key: 7f3a…(uuid-ish, unique per intended order)

{"itemId": 42, "qty": 2, "paymentToken": "…"}
```

Lifecycle of a correctly-keyed write:

```
Attempt 1 (key K, unseen):
  server atomically claims K → executes once → stores {K, fingerprint, response} → returns 201 + order #42

Attempt 2 (same K, same payload — retry / double-click):
  server finds K completed    → returns stored 201 + order #42. No second charge.

Attempt 3 (same K, different payload):
  fingerprint mismatch        → 409/422 conflict. K was spent on a different operation.
```

The header name `Idempotency-Key` is the emerging standard (IETF draft; Stripe popularised the
name and semantics). Older provider-specific spellings (`Idempotent-Replayed` response headers,
vendor `X-Idempotency-Key`) exist — the semantics below are the portable part.

---

## 2. Keys: generation discipline

| Rule | Why |
|---|---|
| **Generate when the intent is formed** (form mounted, checkout started), not per send | All retries of *that* intent must share the key, or the server sees N intents |
| **Rotate only for a new intent** (user edits cart into a genuinely new order, starts a new checkout) | Reusing a completed key for a *different* purchase replays the old result |
| **UUID/cryptographic random, long** | Collisions across users must be impossible; scope still applies (§3) |
| **Persist across the retry window** on the client (survive reload/navigation where the operation survives) | A crash-retry after remount with a fresh key is a duplicate with extra steps |
| **Never derive from payload alone** (hash of body) | Two different users buying the same item collide; and identical replays *should* collide only per-operation — scope + randomness is the design |

Client-side double-click prevention (disabling the button while pending) is a complement, not a
substitute: it covers the pointer, not the timeout-retry, the mobile-network retry loop, or the
second device.

---

## 3. Server mechanics: claim, execute, store, replay

Correct server implementation, in order:

1. **Scope the key:** `(endpoint/operation, authenticated principal, key)`. Two users may hold
   the same key value harmlessly; one user reusing it on a different operation must not replay.
2. **Fingerprint the request** (method + target + canonical body hash, plus relevant auth context).
   Fingerprint stored with the key; mismatch ⇒ conflict response, never replay.
3. **Atomically claim** before executing: unique-constrained insert of `K` in `processing`
   state. The loser of a simultaneous race does not execute — it waits/returns in-progress
   handling (§4).
4. **Execute exactly once** inside the business transaction.
5. **Store the full outcome**: status code, response headers worth replaying (`Location`),
   and body — including *business* errors (422 validation results replay identically; a
   validation failure retried with the same key and payload must fail identically, not
   re-validate into a possible pass after data changed). Infrastructure failures (5xx before
   commit) are the exception: release the claim so retry can re-execute.
6. **Expire deliberately**: retention window (commonly 24 h–7 days) ≥ any realistic client
   retry horizon, then purge. Memory/storage cost is the price of the guarantee, budgeted like
   any other index.

Step 3 is where most home-grown implementations break: check-then-act (`SELECT` then later
`INSERT`) races under double-click concurrency. The uniqueness must live in the storage layer
(unique index / conditional write), with the application reacting to the constraint violation.

---

## 4. In-flight duplicates

While attempt 1 is still executing, attempt 2 with the same key arrives. Options, all safe:

- **Block and then replay** once execution completes (best UX; timeout-bounded).
- **Return `409`/`425 Too Early`** with `Retry-After` — client retries the *same key* after a pause.
- Never execute in parallel: that is precisely the duplicate the key exists to prevent.

`425 Too Early` exists for this case in the status registry; many APIs simply block or 409.
Whichever is chosen, the *client* rule is invariant: retry with the same key, never a new one.

---

## 5. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Duplicate charge on double-click + retry (canonical failure) | No key, or key regenerated per attempt (§2) | Key per logical operation, stable across retries; server dedupe (§3) |
| Retry returns a *different* new order | Client minted fresh key on timeout path | Persist key with the pending intent; reuse until outcome known |
| "It replayed my old order for my new purchase" | Completed key reused for a new intent (§2) | Rotate key when a new logical operation starts |
| Same-key different-cart returns wrong success | Fingerprint not checked (§1 attempt 3) | Store and compare request fingerprint; conflict on mismatch |
| Double execution under simultaneous double-click | Non-atomic claim race (§3 step 3) | Unique constraint on scoped key; loser waits/replays |
| Protection vanishes after ~1 h | Retention shorter than mobile retry horizon / email-link delay | Retention ≥ realistic retry window (§3 step 6) |

---

## 6. Diagnostics

- **Client:** DevTools request Headers — confirm `Idempotency-Key` present, *stable across the
  retry rows*, and new for a genuinely new operation.
- **Server:** dedupe store lookup by key should show scope, fingerprint, state
  (`processing`/`completed`), stored status, and age. A duplicate-charge report resolves in
  one query: two executions, one key, or two keys for one intent.
- **Response tell:** providers commonly add `Idempotency-Replayed: true` on replays; absence
  of the marker on a suspected duplicate proves separate executions happened.

---

## 7. Do / Don't

**Do**

- Generate the key at intent formation, persist it across retries/reloads, rotate only for new intents.
- Implement claim-execute-store-replay with a storage-level uniqueness guarantee and fingerprint check.
- Replay stored responses verbatim, business errors included; release claims only on pre-commit infrastructure failure.
- Scope by operation + principal; retain ≥ realistic retry windows.

**Don't**

- Mint a key per HTTP attempt, derive it from the payload, or reuse it for a next purchase.
- Treat button-disabling as a substitute for server dedupe.
- Check-then-act without a uniqueness constraint under concurrency.
- Retry a POST on timeout without either a key or a reconciliation query ("did order with key K land?").

---

## Sources

- IETF draft, *The Idempotency-Key HTTP Header Field* (header semantics, replay expectations)
- Stripe API documentation, *Idempotent requests* (claim/execute/replay lifecycle, retention)
- RFC 9110 — HTTP Semantics, §9.2 idempotent methods (the gap keys fill)

---


# WEB.02.09 · Error body contract — expanded explanation

## At a glance

Status codes (Parts C–D) carry the *class and category* of a failure in the status line. The
**error body** carries everything status cannot: a stable machine-readable code for branching,
a human message for display/logging, the offending field for forms, and whether retrying could
possibly help. The canonical contract is `{ code, message, field?, retryable? }`.

Five things worth carrying away:

1. **`code` is the API for the UI**: stable, enumerable, documented — branch on it, localise
   from it, test against it. **`message` is for humans** and may change wording freely.
2. **`field` turns a 422 into a form feature** instead of a toast: the input that failed,
   named exactly as the client named it.
3. **`retryable` is server knowledge the client cannot infer**: only the server knows whether
   "try again" can succeed (transient upstream) or cannot (validation, conflict).
4. **`"error": true` is the canonical failure**: the UI can only show what the server explains,
   and a boolean explains nothing — clients resort to inventing copy and misrouting recovery.
5. Error bodies are **public surface**: no stack traces, SQL, or internal topology — a safe
   message plus a correlation/request ID for support (`SEC §6`).

---

## 1. What it is: the contract

```json
{
  "code": "VALIDATION_FAILED",
  "message": "Check the highlighted fields.",
  "field": "email",
  "retryable": false
}
```

| Member | Type | Contract |
|---|---|---|
| `code` | string, required | Stable machine enum (`VALIDATION_FAILED`, `ORDER_CONFLICT`, `RATE_LIMITED`, …). Versioned like any API surface; clients branch and i18n-key on it |
| `message` | string, required | Human-readable, safe to show (or log). Wording may change without breaking clients; must never carry secrets/internal detail |
| `field` | string, optional | The input field at fault, named as the client knows it (`email`). Absent for non-field errors |
| `retryable` | boolean, optional-but-expected | Server's verdict: would an identical retry possibly succeed? `false` for validation/conflict/auth; `true` for transient 502/503/504-class faults |

Extensions that ride along without breaking the core contract:

- **Multiple field errors:** a list form — `"errors": [{"field":"email","code":"INVALID_FORMAT","message":"…"}, …]` — for forms with several invalid inputs (the single-`field` shape is the one-error special case).
- **Correlation:** `requestId`/`traceId` on every error (safe to display, essential for support) — consistent with logging correlation elsewhere (`ARCH §4`).
- **Links/docs:** `type`/`docs` pointers distinguishing error variants (see §4 standard form).
- **Structured detail:** machine-readable sub-data (limit values behind a 429, expected version behind a 412) — namespaced, documented, never string-parsed out of `message`.

What the contract forbids by omission: clients must never need to parse prose to recover
facts. If a fact matters to recovery (which field, retry or not, new version), it gets a member
or a code — not a sentence.

---

## 2. How the UI consumes it (the three branches)

```javascript
if (!res.ok) {
  const err = await res.json().catch(() => ({}));
  switch (err.code) {
    case "VALIDATION_FAILED":
      form.setFieldError(err.field, err.message); break;      // field → input
    case "SESSION_EXPIRED":
      redirectToLogin({ returnTo: location.pathname }); break; // code → auth flow
    case "ORDER_CONFLICT":
      showConflictDialog({ retryable: err.retryable }); break; // code → merge UX
    default:
      showToast(err.message ?? fallbackFor(res.status));        // safe generic
  }
  if (err.retryable) scheduleRetryWithBackoff();               // server verdict, not a guess
}
```

Properties of this shape:

- **Unknown codes degrade gracefully** to status-based generic handling — the contract is
  forward-compatible: new server codes reach old clients as sensible defaults, never crashes.
- **Localisation keys off `code`**, not `message`: translations ship in the client bundle for
  codes the client knows; `message` is the fallback for codes it doesn't.
- **Tests pin `code`s**, not prose: wording changes stay free, behaviour changes stay caught.

---

## 3. `retryable`: why the server must say it

Clients can infer retryability *roughly* from status class (Part C): 5xx often transient, 4xx
rarely. Roughly is the problem — 500s include both flaky-upstream (retry wins) and deterministic
bugs (retry only adds load), and 429 with `Retry-After` is a *scheduled* retry, not an immediate
one. The server, which knows whether the failure committed, whether the upstream is draining,
and whether the payload will ever validate, is the only party that can answer exactly.
`retryable: true` therefore means "identical retry may succeed — with backoff"; `false` means
"change something first (payload, credentials, version) or stop." Clients that ignore the flag
and guess from status alone either hammer deterministic failures or abandon recoverable ones.

---

## 4. The standardised form: `application/problem+json` (RFC 9457)

The industry-standard expression of this contract is **Problem Details**:

```json
HTTP/1.1 422 Unprocessable Content
Content-Type: application/problem+json

{
  "type": "https://api.example.com/problems/validation-failed",
  "title": "Validation failed",
  "status": 422,
  "detail": "email: invalid format",
  "instance": "/requests/9c2f",
  "code": "VALIDATION_FAILED",
  "field": "email",
  "retryable": false
}
```

Mapping to the canonical contract: `code` ↔ stable `type`-suffix/code member, `message` ↔
`detail`/`title` split (instance-specific vs class-level), `status` duplicates the status line
for body-only consumers, `instance` is the correlation hook. Adopting `problem+json` buys
interoperability (tooling, proxies, multiple APIs) without giving up the four canonical members.

---

## 5. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| `"error": true` forces client to invent copy (canonical failure) | Boolean-only error body: no code, no field, no retry verdict | Adopt §1 contract (or `problem+json`, §4) on every error response |
| Generic toast for validation, conflict, and expiry alike | Client branches on status alone / no code in body | Branch on `code`; map per Part D table; fall back by status for unknown codes |
| Form loses context; user retypes everything | No `field` member; 422 body is prose | Per-field `field` (+ list form for multi-error §1) |
| Retry loops against deterministic failures | Client guesses retryability from class (§3) | Server sets `retryable`; client honours it + `Retry-After` where present |
| Stack traces/SQL in user-visible errors | Internal detailserialised into `message` | Safe `message` + `requestId`; detail goes to server logs only |
| Wording change breaks clients/tests | Logic keyed on `message` strings (§2) | Key behaviour and tests on `code`; treat `message` as free prose |
| Support cannot reproduce reported error | No correlation ID in body | `requestId` on every error; ask for it in the UI footer |

---

## 6. Diagnostics

For any failing call, the evidence order is: status (Part D) → body fields (`code` present?
`field`? `retryable`?) → headers (`Retry-After`, request ID). Contract tests should assert the
shape per endpoint: required members present, `code` within the documented enum for that
operation, `field` values matching client field names, and no internal strings in `message`.
A fuzz case worth pinning: unknown-code handling on the client (server ships a new code;
old client must degrade by status, not crash).

---

## 7. Do / Don't

**Do**

- Define a per-API error-code catalogue (code → status, retryable default, UI intent) and version it like the API itself.
- Return `{code, message, field?, retryable?}` (+ request ID) on *every* error, negotiated into the client's error format (Part E).
- Keep `message` safe and localisable-by-code; put detail in logs keyed by request ID.

**Don't**

- Return booleans, bare strings, HTML error pages to APIs, or stack traces in bodies.
- Encode recovery-critical facts only inside `message` prose.
- Change `code` meanings after publication — deprecate and add new codes instead.
- Let the client guess `retryable` when the server knows.

---

## Sources

- RFC 9457 — Problem Details for HTTP APIs (`application/problem+json`, type/title/status/detail/instance)
- RFC 9110 — HTTP Semantics, §15 status definitions the body explains
- MDN, *HTTP response status codes* (error-handling expectations, cross-ref Part D)
