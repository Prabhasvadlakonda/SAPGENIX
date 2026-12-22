# WEB.07 · Modern delivery: CDN, compression, HTTP/2–3 — expanded explanations


---

# WEB.07.01 · Edge caching — expanded explanation

## At a glance

Latency is distance: a request that must round-trip to a single origin region pays that distance
in every TTFB (web-section Part H, `WEB.01.08`). **Edge caching** moves stored copies into PoPs
near users so most requests never travel. Four things worth carrying away:

1. Static assets at the edge are effectively free wins: long TTL, `immutable` (Part B logic, §3).
2. HTML at the edge wants **short TTL + revalidation** (or `stale-while-revalidate`), not forever.
3. Personalized/authorized content must never become a shared edge copy (Parts B/D discipline).
4. Cache invalidation is a *design* problem: versioned URLs, purge APIs, or short TTLs — pick one.

---

## 1. What it is: copies near the user

A CDN replicates cacheable responses across edge locations close to requesters. Cache behavior is
governed by the same `Cache-Control` contract as browsers (web-section-3 Part B):
`s-maxage` for shared edge freshness, `stale-while-revalidate` to hide origin latency behind a
stale-but-served copy, `private`/`no-store` to keep content off shared storage entirely. The edge
lookup adds the cache-key question (web-section-3 Part H: path + meaningful params + buckets,
tracking stripped), and `Vary` variants (web-section-3 Part D) ride along per representation.

What can be edge-cached safely, in descending safety:

| Content class | Edge strategy |
|---|---|
| Hashed static assets | Long/max TTL + `immutable`; new content = new URL |
| Public HTML/documents | Short `s-maxage` + `stale-while-revalidate` + validators (web-section-3 Part C) |
| Public API/JSON | Short TTL keyed on meaningful params; purge on mutation |
| Authorized/personalized | Origin only, or edge-computed personalization *without* storing the personalized body |

The canonical failure — every request round-tripping to one origin region — usually means none of
the above was configured, or a blanket `no-store`/`Set-Cookie` accident disabled shared caching
(a `Set-Cookie` on an HTML response makes many CDNs refuse to store it: audit response headers).

---

## 2. Applying it

- **Static first, HTML second, API last:** ship hashed assets immutable from day one; then put
  public HTML behind a short-TTL + SWR edge rule so deploys propagate in seconds-to-minutes, not
  via fragile global purges; only then consider public JSON caching with mutation-driven purge.
- **Invalidation discipline:** prefer content-addressed URLs (no purge needed) for assets; for HTML
  use TTL+SWR (eventual, bounded staleness) or single-URL purge on deploy with a tested runbook.
  “Purge the whole cache on deploy” as routine converts every release into a cold-cache origin storm.
- **Personalization at the edge, storage never:** edge functions may read cookies/headers to vary
  *which public variant* is served, but the shared stored copy must remain the public variant;
  personalized bodies live at origin or in private browser cache (Part B), never in the shared key.
- **Mind the interactions this section inherits:** cache keys (Part H of §3 — strip `utm_*`),
  `Vary` correctness (Part D of §3), validators for revalidation (Part C of §3), early hints from
  the edge (Part E here) — edge caching multiplies both good and bad configurations.

### Worked TTL ladder (one origin, three classes)

| Class | Edge rule | Invalidation story |
|---|---|---|
| `/static/app.a3f9c1.js` (hashed) | `public, max-age=31536000, immutable` | None needed — URL changes with content |
| `/` HTML shell | `s-maxage=60, stale-while-revalidate=300` + strong ETag | Bounded staleness ≤60 s; revalidation heals |
| `/api/public/products` JSON | `s-maxage=30, stale-while-revalidate=60`, keyed without tracking params | Short TTL, or purge on mutation event |

The ladder’s logic is freshness *risk*, priced per class: hashed assets risk nothing at any TTL;
HTML risks serving an old pointer to new assets for the TTL window (bounded, acceptable); public
JSON risks stale data bounded by its TTL. The common failure is pricing every class identically —
either a single long TTL that strands HTML deploys, or a single `no-store` that strands the whole
cache. Write the ladder down per template; review it whenever a new response class is introduced.

### The `Set-Cookie` trap, stated once

A single `Set-Cookie` header on an otherwise perfectly cacheable HTML response makes many
shared caches refuse to store it — sessions, analytics tags, and A/B frameworks emit cookies
reflexively on document responses. The fix is architectural, not header-wrangling: move
cookie-setting to the endpoints that need it (or to client-side writes), keep document responses
cookieless and edge-cacheable, and personalize at the edge from request signals without setting
cookies on the shared variant (§2). Audit for stray `Set-Cookie` on HTML before tuning TTLs:
it is the silent kill-switch behind many “CDN enabled, hit ratio zero” escalations.

---

## 3. Diagnostics

- Response headers at the edge: `Age`, cache-status (`HIT`/`MISS`/`cf-cache-status` and kin),
  `Cache-Control` actually delivered — compare intended vs. effective TTL per class.
- Hit-ratio dashboards per URL class; a near-zero ratio on public HTML means key fragmentation
  (web-section-3 Part H) or blanket no-store — both §1/§2 fixes.
- TTFB by geography (field data/RUM): the single-origin-round-trip signature is TTFB growing with
  distance from the origin region.
- `Age` header arithmetic: `Age` close to TTL with fresh hits means the ladder (§2) is working; `Age`
  pinned at 0 on public HTML means the edge is a pass-through wearing a CDN badge.
- Deploy correlation: hit-ratio cliffs at release times identify purge storms (§4) before users do.

---

## 4. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Every request round-trips to a single origin region (canonical) | Nothing edge-cacheable configured; or `Set-Cookie`/`no-store` blanket | §2 ladder: immutable assets, then HTML TTL+SWR |
| Stale HTML lives for hours after deploy | Long edge TTL without SWR/purge plan | Short `s-maxage` + SWR; versioned assets carry freshness |
| One user’s page served to another | Personalized body stored in shared cache | `private`/`no-store` on authorized responses; origin-only personalization |
| Origin melts right after every deploy | Full purge → cold cache thundering herd | TTL+SWR rollover; staggered/purge-by-tag invalidation |

---

## 5. Do / Don't

**Do**

- Cache by class (immutable assets → short-TTL HTML → keyed public JSON), with a named invalidation story per class.
- Verify effective TTLs and hit ratios at the edge, per geography.

**Don't**

- Round-trip a single origin for deliverable-from-edge content; purge-everything as a release ritual.
- Store personalized bodies in shared edge cache under any key cleverness.

---

## Sources

- RFC 9111 — HTTP Caching (shared caches, `s-maxage`, SWR)
- web.dev — *HTTP caching*, CDN/edge performance guidance
- MDN — *Cache-Control*, CDN cache keys

---


# WEB.07.02 · Compression — expanded explanation

## At a glance

Text compresses extremely well — HTML/CSS/JS/JSON/SVG routinely shrink **70–90%** — and the wire
saving is pure latency and bandwidth, especially on mobile. The craft is choosing the codec per
asset class and never compressing what is already compressed. Four things:

1. **Brotli** for static text (best ratios), **gzip** as the universal fallback, both negotiated.
2. Precompress static assets at build time; let the CDN serve the `.br`/`.gz` variant directly.
3. **Never compress** images/video/audio/archives — they are already entropy-coded; CPU is wasted
   and size can grow.
4. Negotiation is `Accept-Encoding` + `Content-Encoding`, with `Vary` keeping variants separate.

---

## 1. What it is: codecs and where each wins

| Codec | Best for | Notes |
|---|---|---|
| Brotli (`br`) | Precompressed static text (JS/CSS/HTML/SVG/fonts) | ~15–25% smaller than gzip on text; higher encode CPU — precompress at build |
| gzip | Dynamic text, universal fallback | Slightly larger; cheap enough for on-the-fly at moderate levels |
| Zstd (where supported) | Emerging static/dynamic text | Growing browser support; check before relying |
| None | PNG/JPEG/WebP/AVIF, MP4/WebM, MP3, zip/wasm.gz-likes | Already compressed; recompression wastes CPU, may inflate |

Delivery mechanics: the server/CDN inspects `Accept-Encoding`, selects the variant, and labels it
`Content-Encoding: br|gzip`. Caches key on that negotiation (`Vary: Accept-Encoding`, web-section-3
Part D — usually CDN-managed; verify, don’t assume). Sizes quoted in DevTools are the *transfer*
sizes; the “Size” column vs “Resource Size” gap is compression made visible.

---

## 2. Applying it

- **Precompress the static corpus at build** (Brotli quality ~11 offline cost is paid once, in CI)
  and serve variants by negotiation; the edge then does zero encode CPU per request. Dynamic HTML/
  JSON gets on-the-fly gzip (or Brotli at a CPU-sane level) — measure origin CPU against TTL gains.
- **Classify before enabling:** text types compress; media/binary types pass through untouched.
  A blanket “compress everything” rule burns CPU to make a JPEG *larger* and slower.
- **Mind dynamic-compression side channels:** compressing reflected secrets alongside attacker
  input is the BREACH-shaped risk class; authenticated dynamic responses merit review of what is
  compressed together (practical posture: TLS + token hygiene first, compression level sanity).

### Level and placement decisions

| Situation | Placement | Level guidance |
|---|---|---|
| Static JS/CSS/HTML/SVG corpus | Precompressed at build, served by edge on negotiation | Brotli max available in CI (cost paid once) |
| Dynamic HTML/JSON at origin | On-the-fly at edge or origin | Brotli moderate, or gzip — CPU measured per byte saved |
| Fonts (woff2) | Pass through | woff2 is already compressed; recompression adds CPU, saves ~0 |
| WASM binaries | Pass through (or transport-level gzip where pipeline expects) | Already high-entropy; verify, don’t assume |

Two placement traps recur. First, compressing at *both* origin and edge (double `Content-Encoding`
or recompressing an already-encoded body) — the bytes still arrive, the CPU bill doubles, and
debugging the negotiated variant becomes guesswork; exactly one layer owns encoding per hop.
Second, negotiating variants the cache then mixes: the encoded representation is a different
cache entry (Part D of §3 `Vary`), so a CDN rule that serves `.br` files by file-extension
heuristics without `Accept-Encoding` discrimination will eventually serve Brotli bytes to a
gzip-only client — verify negotiated variants end-to-end (§3), not just file presence on disk.

### Fonts and WASM: the pass-through exceptions, precisely

Webfonts in woff2 are already Brotli-class compressed at build time — transport recompression
measures ≈0 savings at full CPU price, the clearest pass-through case in §1’s table. WASM
binaries sit one rung lower: some pipelines gzip them for legacy clients, but the .wasm payload
is high-entropy by construction, so gains are marginal and must be *measured per binary* before
enabling. The reusable habit: classify by measured entropy (try compressing a sample in CI and
record the ratio per type), let the table follow data, and revisit when format support shifts
(e.g. a type gaining native browser compression) rather than encoding folklore in CDN rules.
- **JSON APIs are text too:** the canonical 400 KB uncompressed JSON on mobile is usually a missing
  `Content-Encoding` at one proxy hop, not an algorithm problem — verify end-to-end (below).

---

## 3. Diagnostics

- DevTools Network: `Content-Encoding` present? Transfer size ≪ resource size? A missing header on
  a text response *through* a proxy names the hop that stripped it.
- `curl -H "Accept-Encoding: br"` checks the negotiated variant directly.
- Origin CPU/latency before-after when enabling dynamic Brotli: gains must exceed encode cost.
- Compare transfer vs. resource size per content-type in RUM: a shrinking gap over time usually
  means a new response type (or a proxy hop) joined delivery uncompressed.
- Variant spot-checks by `Accept-Encoding` (`br`, `gzip`, absent) confirm negotiation actually
  discriminates — three curls that catch the double-encode and mixed-variant traps of §2.

---

## 4. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Uncompressed 400 KB JSON on mobile (canonical) | `Content-Encoding` stripped/missing at a hop; or `Accept-Encoding` mishandled by cache | Verify end-to-end negotiation; fix the stripping hop; `Vary` correctness |
| CPU-bound origin after “turn on Brotli everywhere” | On-the-fly high-level Brotli on dynamic bodies | Precompress statics; sane dynamic level or gzip |
| Images got slower/larger after compression rollout | Compressing already-compressed media | Pass-through media types (§1) |
| Wrong variant served (br bytes to gzip-only client) | Variant cached without `Vary: Accept-Encoding` | CDN negotiation rules + `Vary` (web-section-3 Part D) |

---

## 5. Do / Don't

**Do**

- Precompress static text (Brotli) with gzip fallback; pass media through; verify per-hop headers.

**Don't**

- Compress images/video/archives; enable maximum-level dynamic Brotli origin-wide sight unseen.

---

## Sources

- RFC 9110 — `Content-Encoding`, content negotiation
- MDN — *Brotli*, `Accept-Encoding`, `Content-Encoding`
- web.dev — *Text compression* / delivery optimization guidance

---


# WEB.07.03 · HTTP/2 multiplexing — expanded explanation

## At a glance

HTTP/2 replaces many parallel HTTP/1.1 connections with **one connection per origin carrying many
concurrent streams**, framed binary with HPACK header compression. The 6-connection limit (and
the domain-sharding workaround it forced) disappears — and sharding becomes pure cost. Four things:

1. Multiplexing lets one origin serve dozens of concurrent requests over a single TLS connection.
2. HPACK compresses the repeated headers HTTP/1.1 resent verbatim per request.
3. **No domain sharding:** extra origins mean extra handshakes, cookies suites, and key splits.
4. Keep requests reasonable anyway: bundling/granularity trade-offs survive multiplexing.

---

## 1. What it is: streams over one connection

HTTP/1.1 parallelism was bought with connections: ~6 sockets per origin, each paying DNS + TCP +
TLS (web-section Parts B–C, `WEB.01.05`). HTTP/2 frames each request/response as numbered
**streams** interleaved on one connection: the browser opens one TLS session (ALPN-negotiated
`h2`) and multiplexes everything over it. Head-of-line blocking at the *transport* (TCP) layer
remains — one lost segment delays all streams’ bytes behind it — which is precisely the gap
HTTP/3/QUIC closes (Part D).

**Server push**, once the flagship feature, is deprecated and removed in major browsers: do not
architect on it. Prioritization exists (`priority`/`weight` signals), with browser implementations
varying — another reason request *count* hygiene (below) still matters.

---

## 2. Applying it

- **One origin, no sharding:** consolidate `static1.`/`static2.` hosts back to the main origin;
  every shard was a separate origin (web-section-6 Part A) paying its own Part-C handshake bill
  and splitting cache keys, cookies, and connection reuse. Legacy sharding now costs strictly
  more than it saves.
- **Keep requests reasonable:** multiplexing removes the connection ceiling, not per-request
  overhead (headers after HPACK are small but scheduling, caching granularity, and parse costs
  remain). Bundle/split by *cache lifetime and route* (route-level chunks), not by 2010-era
  connection anxiety either way.
- **Enable it where it counts:** HTTP/2 requires TLS in all major browsers (cleartext h2c is a
  localhost/datacenter concern); edge/CDN termination usually provides it by default — verify
  the negotiated protocol in DevTools (`h2` in the Protocol column) before tuning anything else.
- **Watch the top-of-stack effects:** one connection means one congestion window and one
  slow-loss domain; on lossy mobile paths HTTP/3 (Part D) is the next lever, not more connections.

### Request-count hygiene after multiplexing

Removing the connection ceiling changes the bundling calculus, it does not abolish it:

| Old 1.1 instinct | HTTP/2 reality |
|---|---|
| Concatenate everything into one giant bundle to save connections | One bundle = one cache unit: a one-line change busts the whole file for every user |
| Sprinkle per-icon/per-widget requests freely (streams are free) | Each stream still pays scheduling, HPACK (small but non-zero), header blocks, and server work |
| Shard across hostnames to parallelize | One origin; parallelism is streams, shards are pure overhead (§2) |

The stable rule: **split by cache lifetime and route**, concatenate only within a lifetime class.
A vendor chunk (changes monthly), a route chunk (changes per release), and a hashed micro-asset
each cache on their own clock — granularity HTTP/1.1 discouraged, HTTP/2 makes cheap. Conversely,
the request *floor* still exists: thousands of micro-requests (telemetry beacons, per-row fetches)
should be batched at the application protocol level, because stream setup and server handling —
not connections — become the measurable cost. Measure request count per page view as a budget line
alongside bytes; multiplexing hides count pathologies until origin CPU presents the bill.

### Certificate and connection arithmetic, revisited

Consolidating shards (canonical failure, §4) pays a quantifiable bundle per removed origin:
one TLS handshake (1–2 RTTs saved per Part C of §1), one HPACK context warm instead of cold,
one congestion window instead of competing ones, and one cookie/cache-key namespace instead of
four. The mirror-image trap is consolidating *across trust boundaries* to save connections —
compromised-subdomain blast radius (web-section-6 Part A) is priced in a different currency
than RTTs. Multiplexing argues for one origin *per trust zone*, which in practice is one
origin for static delivery, full stop.

---

## 3. Diagnostics

- DevTools Protocol column (`h2` vs `http/1.1`) per request — a silent downgrade to 1.1 at one
  hop (proxy without h2) reimposes every 1.1 cost invisibly.
- Waterfall shape: many parallel rows on one connection = multiplexing working; serialized rows
  on separate connections = sharding or 1.1 fallback to hunt.
- `curl --http2 -I` against origin/edge confirms negotiation outside the browser.
- Count streams/connections per page view: many connections to one origin in an h2 world means
  the legacy-sharding debt (§4) is still being paid.
- Watch for `ERR_HTTP2_*` class errors in console/field data — pushed-stream and priority
  incompatibilities surface there, not in aggregate latency.

---

## 4. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Legacy sharding now costs extra connections (canonical) | Pre-HTTP/2 workaround kept after upgrade | Consolidate to one origin; remove shards (§2) |
| “HTTP/2 enabled” but 1.1 performance | A hop negotiated 1.1 (cleartext/proxy) | End-to-end h2 verification per hop (§3) |
| Dozens of tiny requests still slow | Multiplexing mistaken for free requests | Route-level bundling/splitting by cache lifetime |
| Reliability plan built on server push | Push deprecated/removed | Preload via hints (Part E, `WEB.01.07`) instead |

---

## 5. Do / Don't

**Do**

- Run one origin over h2 end-to-end; bundle by route/cache lifetime; verify protocol per hop.

**Don't**

- Shard domains for connection parallelism; design around server push.

---

## Sources

- RFC 9113 — HTTP/2 (framing, streams, HPACK)
- MDN — *HTTP/2*, server push deprecation

---


# WEB.07.04 · HTTP/3 and QUIC — expanded explanation

## At a glance

HTTP/3 runs over **QUIC** (UDP): independent streams with no transport head-of-line blocking,
0-RTT resumption, and connection migration across network changes. It is the lossy-mobile-network
upgrade — and it does nothing for server think time. Four things:

1. QUIC streams are independent at the transport: a lost packet stalls only its stream’s bytes.
2. TLS 1.3 is integrated into QUIC’s handshake; resumption can offer 0-RTT early data.
3. Discovery happens via `Alt-Svc`/HTTPS DNS records, always with HTTP/2 fallback intact.
4. Enable it at the CDN/edge; measure flow delivery, not origin compute, for the win.

---

## 1. What it is: QUIC under HTTP/3

HTTP/2 multiplexed streams over one TCP connection, but TCP delivers bytes **in order**: one lost
segment blocks every stream behind it (head-of-line blocking) — painful exactly where mobile
radio links drop packets routinely. QUIC moves ordering into the streams themselves: each stream
is an independent byte sequence over UDP, so loss triggers retransmission within the affected
stream while others proceed. Connection IDs let the session survive a Wi-Fi→cellular address
change (connection migration) instead of dying with the old 4-tuple. The handshake merges TCP+
TLS1.3 costs (1-RTT cold, 0-RTT resumed with replay-sensitive early data), and everything is
encrypted by construction.

| Property | HTTP/2 over TCP | HTTP/3 over QUIC |
|---|---|---|
| Loss handling | Whole-connection stall behind lost segment | Per-stream retransmission |
| Handshake | TCP + TLS (1–3 RTT) | Integrated QUIC+TLS (1 RTT, 0-RTT resume) |
| Network change | Connection dies, reconnect | Migrates via connection ID |
| Discovery | ALPN `h2` | `Alt-Svc: h3=…` header / HTTPS DNS record, HTTP/2 fallback |

---

## 2. Applying it

- **Enable at the CDN/edge, keep fallback everywhere:** browsers discover h3 opportunistically
  (advertised via `Alt-Svc` or HTTPS/SVCB DNS hints, web-section Part B §3) and fall back to
  HTTP/2 transparently. UDP-blocked networks (some corp/hotel Wi-Fi) must degrade gracefully —
  they do, if h2 remains enabled; “h3 only” configs convert a transport preference into an outage.
- **Expect the win where loss lives:** poor-radio mobile, long-tail packet loss, network switches
  mid-session (trains, elevators). On clean wired paths the delta is small — measure by network
  cohort, not global averages.
- **Do not credit QUIC with origin fixes** (canonical caution): TTFB dominated by server think
  time, uncached origin fan-out, or oversized payloads is unchanged by transport. h3 delivers the
  response sooner *once produced*; it does not produce it sooner.
- **0-RTT discipline:** early data is replayable by design; idempotent-safe endpoints only
  (web-section-2 Parts A/B logic applies at the transport layer too), and anti-replay is an
  edge/server configuration duty, not a client choice.

### Rollout checklist

1. **Advertise discovery correctly:** `Alt-Svc: h3=":443"` (or HTTPS/SVCB DNS) from the terminating
   edge; browsers upgrade opportunistically and remember per origin — a wrong port/tls config in
   the advertisement fails silently back to h2, not loudly.
2. **Keep h2 fully functional forever:** every h3 gain measured is against an h2 floor that must
   remain production-grade (UDP-blocked corp networks live there permanently).
3. **Instrument the mechanisms, not just protocol share:** 0-RTT acceptance rate, migration
   events, retransmission by stream — protocol-column `h3` alone proves negotiation, not benefit.
4. **Restrict 0-RTT at the edge policy level** to safe/idempotent request classes (§2), and verify
   anti-replay handling with the CDN/origin team before enabling acceptance broadly.
5. **Cohort the verdict:** compare lossy-mobile vs clean-desktop field metrics separately; a
   global average can hide a real mobile win inside desktop noise — or credit h3 for a concurrent
   origin deploy (§3).

### UDP path realities worth knowing before rollout

QUIC’s UDP substrate is its strength and its deployment surface: some enterprise firewalls and
tunnelled VPNs throttle or block non-443 UDP, captive portals eat the first packets, and ECMP
load-balancing occasionally splits a flow across paths QUIC must re-converge. None of these is a
reason to delay h3 — fallback (§2) absorbs them — but all of them belong in the rollout
expectations: a small stubborn h2 cohort in the field telemetry is the network’s fingerprint,
not a configuration bug. Log negotiation outcome *and* fallback reason where the edge allows;
“h2 because UDP unreachable” and “h2 because never advertised” demand opposite responses.

---

## 3. Diagnostics

- DevTools Protocol column shows `h3` when negotiated; absence after `Alt-Svc` advertisement
  points at UDP path blocking or edge config.
- Field comparison by network type (RUM): h3 gains should concentrate in lossy cohorts (§2);
  flat gains everywhere suggest measurement noise or a confounded deploy.
- Server/edge QUIC metrics (0-RTT acceptance, migration events) confirm resume/migration paths fire.
- Packet-loss cohort split (good vs poor radio) in field data: h3’s measured advantage should
  grow with loss; a flat line across cohorts usually means h3 is not actually negotiating (§3).
- UDP-blocked environments (corp Wi-Fi) in support telemetry: h2 fallback firing there is the
  design working, not an h3 failure (§2).

---

## 4. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Assuming it fixes server think time (canonical) | Transport upgrade credited with origin compute | Profile TTFB components first (`WEB.01.08`); fix origin, then transport |
| h3 works on phone data, dead on office Wi-Fi | UDP blocked, no usable fallback | Keep h2 enabled end-to-end (§2) |
| No measured gain on desktop fleet | Clean paths had no loss to heal | Cohort by loss/network before judging (above) |
| Duplicate effects on resumed requests | 0-RTT replay accepted on non-idempotent endpoint | Restrict early data to safe/idempotent reads |

---

## 5. Do / Don't

**Do**

- Enable h3 at the edge with h2 fallback; measure by lossy-network cohort; gate 0-RTT to safe reads.

**Don't**

- Ship h3-only; blame or credit QUIC for origin latency.

---

## Sources

- RFC 9114 — HTTP/3; RFC 9000 — QUIC
- MDN — *HTTP/3*, `Alt-Svc`

---


# WEB.07.05 · Early hints (103) — expanded explanation

## At a glance

**103 Early Hints** is an interim response the server/edge sends *while the final response is
still being produced*, carrying `Link: rel=preload` hints the browser can act on immediately —
starting critical preloads before the HTML head is even discovered. Four things:

1. The browser preloads hinted assets during the server’s think time instead of after it.
2. The edge can emit 103s instantly (from cached knowledge) while origin HTML generation runs.
3. Hints must name assets the page will actually use,above the fold — waste is the failure mode.
4. The same `Link` headers repeat on the final response as the fallback for unsupported clients.

---

## 1. What it is: hints before HTML

Normal preload discovery waits for bytes: HTML arrives, parser/preload-scanner finds
`<link rel=preload>` or the hero `<img>` (web-section-4 Part C). 103 inverts the wait: the moment
a request hits the edge, a `103` interim block streams `Link: </fonts/x.woff2>; rel=preload;
as=font` style hints while the origin renders. Browsers with 103 support begin those fetches
concurrently with the still-pending final response — critical font/CSS/hero bytes overlap server
compute time instead of stacking after it. Final-response duplication of the same `Link` headers
keeps non-supporting clients correct (they simply discover hints the classic way).

| Aspect | Classic preload (in HTML) | 103 Early Hints |
|---|---|---|
| Discovery time | After HTML bytes arrive | Immediately on request, pre-HTML |
| Overlaps server think time? | No | Yes |
| Client support needed | Broad | Growing (feature-check by behaviour/protocol logs) |
| Duplication risk | n/a | Final-response `Link` repeats; browsers dedupe |

---

## 2. Applying it

- **Hint only the true critical set:** the LCP hero image, the critical font(s), critical CSS —
  the assets Part C of §4 would name. The canonical failure (preloading assets the page never
  uses) wastes the very bandwidth early hints exist to save and can *delay* the real critical
  resources by competing with them.
- **Emit at the edge when possible:** the edge knows the template’s critical set without waiting
  for origin rendering; origin-generated 103s are valid but surrender part of the head start.
- **Keep the final-response `Link` headers:** they are the compatibility path, and double-hinting
  is deduped by browsers — do not choose between 103 and final headers, send both.
- **Measure honestly:** gains appear only where server think time actually precedes discovery
  (slow-origin HTML) and 103 is supported by the measured cohort; a fast cached origin leaves
  little gap to overlap — that is success context, not 103 failure.

### Hint-set audit (the whole game)

A correct 103 block is short and boring:

```
HTTP/1.1 103 Early Hints
Link: </assets/hero.a3f9.webp>; rel=preload; as=image; fetchpriority=high
Link: </fonts/inter-var.woff2>; rel=preload; as=font; type="font/woff2"; crossorigin
Link: </assets/critical.91bc.css>; rel=preload; as=style
```

Audit rules that keep it boring:

- **Every hinted URL must be used by the rendered page** — verify against the final HTML (Part C
  of §4 audit); an unused hint is a bandwidth tax paid on every navigation.
- **`crossorigin` where the eventual fetch is CORS-mode** (fonts especially): a preload fetched
  without the matching credentials mode can double-download the same asset.
- **Priority is part of the hint** (`fetchpriority=high` on the hero): an unprioritized hint set
  starting simultaneously can queue the LCP asset behind lower-value fetches.
- **Re-audit on template change:** the hint set is a contract with the template’s critical path
  (§4 Part G); when the hero or font strategy changes, the 103 block changes in the same deploy.

### What 103 cannot do

Early hints move *discovery* earlier; they do not move origin compute, CSSOM construction, or
layout (web-section-4 pipeline). A page whose first paint waits on 300 KB of CSSOM gains a head
start on fetching that CSS and loses nothing else — the parser still waits for the sheet itself.
Nor do hints substitute for the fixes in Parts A–C of §4 (render-blocking audit): hinting a
blocking stylesheet earlier is a smaller win than unblocking it. Sequence matters: unblock first
(§4), then hint the survivors (here), then measure — each step’s gain is independent and the
order prevents crediting hints for blocker removals or vice versa.

---

## 3. Diagnostics

- Network waterfall shows the `103` response block with `Link` headers preceding the `200`
  document — its presence/absence per hop isolates edge vs. origin emission.
- Verify in traces that hinted fetches start *before* document arrival; started-after means the
  client ignored 103 (support) or the hint arrived with the final response only.
- Audit hinted-but-unused preloads in Coverage/Lighthouse: unused early hints are pure waste.
- Diff the 103 `Link` set against the final response’s: drift between them means the edge and
  origin templates disagree about the critical path — one of them is stale (§2 audit).
- Double-fetch detection: the same asset fetched twice (hint + discovery) without dedupe points
  at credentials-mode/`crossorigin` mismatch in the hint (§2).

---

## 4. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Preloading assets the page never uses (canonical) | Hint set copied from inventory, not critical path | Hint only LCP-critical assets (§2); audit unused |
| No effect measured | Origin already fast/cached, or client cohort lacks 103 support | Measure by cohort; keep final-response hints as the floor |
| Critical asset delayed *by* hints | Low-value hints competing for bandwidth/connections | Prune to the true critical set; priority-order hints |
| 103 works at edge locally, absent in prod | Intermediate hop strips interim responses/Link | Verify per-hop (§3); emit at the terminating edge |

---

## 5. Do / Don't

**Do**

- Hint the small, verified critical set (hero, critical font/CSS) at the edge; repeat `Link` on the final response.

**Don't**

- Preload speculatively “everything above the fold-ish”; treat 103 as a substitute for server speed.

---

## Sources

- RFC 8297 — HTTP 103 Early Hints (`Link` header hints)
- MDN — *103 Early Hints*, `Link`, preload

---


# WEB.07.06 · Service worker as network layer — expanded explanation

## At a glance

A service worker is an origin-scoped, programmable network proxy in the browser: it intercepts
`fetch` events and answers from **Cache Storage** (explicitly versioned) when the strategy says
so. That enables offline support and instant repeat loads — and, misconfigured, a stale shell
served forever. Four things worth carrying away:

1. Strategies are per resource class: cache-first (hashed assets), network-first (HTML/APIs).
2. Caches are **versioned by name**; activation must delete old versions deliberately.
3. The update lifecycle (install → waiting → active) needs an explicit update UX or rollout rule.
4. Secure context (HTTPS/localhost) and scope are hard prerequisites, checked before anything runs.

---

## 1. What it is: lifecycle and strategies

**Lifecycle:** registration → *install* (precache shell/assets) → *waiting* (new version ready;
old clients still controlled) → *activate* (old caches deletable; `clients.claim()` takes control
of open pages) → *fetch* interception per request. Skipping the waiting state
(`skipWaiting()` + `clients.claim()`) updates instantly but can mix old-page/new-cache pairs
mid-session — a consistency decision, not a free upgrade.

| Strategy | Pattern | Fits |
|---|---|---|
| Cache-first | Cache → network (store miss) | Hashed static assets, fonts, images |
| Network-first | Network → cache fallback | HTML documents, navigations |
| Stale-while-revalidate | Cache now, refresh background | Safe public JSON, images |
| Network-only | Always origin | Authenticated/sensitive API calls (never shared-cache personal data) |

Cache Storage is separate from HTTP cache (Part A): entries persist under cache *names* you
choose (`shell-v12`), survive browser HTTP-cache eviction policy, and are invisible to other
origins. Versioning is therefore entirely yours: new deploy = new cache names + activate-time
cleanup of predecessors, or the old shell outlives every deploy.

---

## 2. Applying it

- **Cache-first only where URLs are content-addressed** (hashed assets, Part A logic): the URL
  changes iff content does, so a cache-first hit can never be stale-by surprise.
- **HTML is network-first** (fall back to cached shell only offline/timeout): documents are the
  update *pointer* to new assets; cache-first HTML pins users to the old pointer forever — the
  canonical stale-shell failure is precisely this plus no update flow.
- **Ship an update flow:** detect `waiting` worker → prompt (“new version ready”) or auto-update
  with state-safety review; let the page reload under the new worker. Silent permanent waiting
  is how “the SW never updates” happens in the wild.
- **Version and clean up:** bump cache names per deploy; on activate, delete all non-current
  caches; precache only the app shell (runtime-cache the rest lazily) to keep install fast.
- **Never cache authenticated responses** in shared Cache Storage without per-user keying and
  eviction-on-logout discipline; network-only for credentialed APIs is the safe default (Part E
  of §6 grants do not sanitize stored copies).

### Update sequence, step by step

1. **Deploy** ships a new worker script (byte-different) plus version-bumped cache names (§1).
2. **Install** runs: precache the new shell; failure here (a 404 in the precache manifest) aborts
   the update cleanly — the old worker keeps serving, which is why precache lists belong in CI.
3. **Waiting:** the new worker parks; open pages remain controlled by the old worker. The page
   detects `waiting` (via `registration.waiting` / `updatefound`) and offers the update.
4. **User accepts** (or policy auto-updates with state-safety review): page posts
   `skipWaiting` to the waiting worker; it activates, deletes predecessor caches (§2 cleanup),
   and `clients.claim()` takes control of open pages.
5. **Page reloads under the new worker** (controlled by the update prompt), fetching the new
   network-first HTML, which now points at the new hashed assets — the loop closes with no
   mixed-version window. Skipping step 4’s coordination is how old-page/new-cache hybrids form;
   skipping step 1’s versioning is how they become permanent.

### Scope discipline and failure containment

The worker’s scope (its directory subtree) bounds both power and blast radius: register at the
narrowest path that covers the app shell, because every in-scope navigation/API fetch becomes
interception surface your code must answer for — an unhandled route in a broad worker can brick
paths that were never meant to be programmable. Contain strategy bugs per class (§2): a broken
HTML strategy degrades to network-first fallback, a broken asset strategy to network fetch, never
to a blank page — write the fetch handler’s default branch as *network*, so unknown future
request types fail open to the origin instead of failing closed to emptiness.

---

## 3. Diagnostics

- DevTools → Application → Service Workers: state (installing/waiting/active), update on reload
  checkbox, and which clients are controlled — “waiting forever” is visible here first.
- Cache Storage panel lists cache names/entries per version; stale `shell-vN-1` survivors name
  the missing activate cleanup.
- Network panel “from ServiceWorker” provenance per request proves which strategy answered.
- Version census in the field: registration scopes reporting worker script URL/version_url —
  a long tail of old versions in telemetry is the stale-shell failure (§4) measured, not guessed.
- Offline drills in CI (DevTools offline toggle + reload): shell loads, HTML falls back, hashed
  assets hit cache — each strategy in §1 exercised, none assumed.

---

## 4. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Stale shell served forever because SW never updates (canonical) | Cache-first HTML + no update flow/cleanup | Network-first HTML; versioned caches; waiting-worker prompt (§2) |
| Mixed old page + new assets after deploy | `skipWaiting` mid-session without reload coordination | Controlled update + reload pattern |
| Offline works, online shows yesterday’s API data | Sensitive/dynamic responses cached cache-first | Network-only/SWR-with-revalidation per class (§1) |
| Install fails silently in production | Non-secure context, scope error, precache 404 | HTTPS/scope checks; precache manifest validated in CI |

---

## 5. Do / Don't

**Do**

- Strategy per class (cache-first hashed, network-first HTML), versioned cache names, activate-time cleanup, explicit update UX.

**Don't**

- Cache-first documents; skip `skipWaiting` consequences; store credentialed responses casually.

---

## Sources

- MDN — *ServiceWorker*, Cache Storage API, fetch strategies
- web.dev — *Service workers*, offline/precache guidance

---
