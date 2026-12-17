# WEB.01.01 · URL anatomy — expanded explanation

> Companion to `01-web-platform.md` §1. **Non-normative.** IDs, section counts and canonical
> wording stay in the reference file and in `SKILL.md`; this file only adds depth. Nothing here
> renumbers or adds a concept ID — the ledger keeps §1 at 8 concepts.
>
> This file holds eight expansions, in §1 order: **Part A** = `WEB.01.01` URL anatomy,
> **Part B** = `WEB.01.02` DNS resolution order, **Part C** = `WEB.01.03` TCP + TLS handshake,
> **Part D** = `WEB.01.04` Request/response cycle, **Part E** = `WEB.01.05` Keep-alive and
> connection reuse, **Part F** = `WEB.01.06` Redirects, **Part G** = `WEB.01.07` Resource hints,
> **Part H** = `WEB.01.08` TTFB.
> The filename predates Parts B–H and is kept so existing links do not break.

---

## At a glance

A URL is simultaneously **an address** (enough for the browser to fetch) and **an identifier**
(what routing, caching, origins and sharing key off). A wrong component is therefore a wrong
request, not a wrong response — which is why this is P0 and why it sits first in §1.

Five things worth carrying away:

1. Only **path + query** reach the server. The fragment is client-only.
2. The URL is **opaque to the server**: `/users/42` vs `?user=42` is convention, not platform.
3. Browsers implement the **WHATWG URL Standard**, not RFC 3986. `new URL()` is the truth.
4. Parsing **normalizes**. Compare `new URL(x).href`, never the raw strings.
5. Parsing success is **not** safety. `javascript:`, `data:` and `example.com@evil.com` all parse.

---

## 1. What it is

### Two natures in one string

| Nature | Question it answers | Consumers |
|---|---|---|
| Address | *How* and *where* to fetch | scheme, DNS, socket, HTTP request line |
| Identifier | *What* this thing is | router, cache key, analytics, auth scope, share link |

Most URL bugs come from optimising one nature and breaking the other — e.g. hash routing
preserves the identifier for the client but destroys the address for the server.

### Three distinctions that are usually blurred

- **URI / URL / IRI.** RFC 3986 and 3987 separate them. WHATWG collapses them on purpose:
  *"Standardize on the term URL. URI and IRI are just confusing."* Where implementations differ —
  backslashes in `http(s)`, spaces, `%` handling, IPv4 shorthand — **WHATWG wins**, because that
  is what browsers run.
- **URL string vs URL object.** A string is bytes. `new URL()` produces the parsed record
  (scheme, username, password, host, port, path segments, query, fragment). The object is a
  *normalized* artefact, not a faithful copy.
- **Absolute vs relative.** An absolute URL has a scheme. A relative one is only meaningful
  against a base: the document URL, or the second argument to `new URL`.

### The pipeline, in order

```
input ──parse (against base)──► normalize ──serialize──► origin ──policy──► DNS/TCP/TLS ──► request
```

Consequences of that ordering:

- A malformed URL fails **before** any network activity (`TypeError`).
- A CORS failure happens **after** the request was sent — the server did receive it.
- Parse → serialize is **idempotent** by specification. That is a design goal, not an accident.

---

## 2. Anatomy

```
  https://user:pass@api.example.com:8443/v1/orders/42?expand=items&sort=-date#receipt
  └─┬──┘ └──────┬──────┘└──────┬───────┘└┬─┘└──────┬──────┘└────────┬─────────┘└──┬───┘
  scheme     userinfo         host      port     path             query        fragment
            └────────────── authority ───────────┘
```

| Component | Rule that actually bites | Typical bug |
|---|---|---|
| **scheme** | Lowercased. `http/https/ws/wss/ftp/file` are *special*: they get default ports and treat `\` as `/`. | `javascript:` accepted from user input |
| **userinfo** | `user:pass@` precedes the host. Deprecated for auth. | `https://trusted.com@evil.com/` fetches **evil.com** |
| **host** | Lowercased; IDN → punycode (`faß.example` → `xn--fa-hia.example`); IPv4 shorthand (`0` → `0.0.0.0`); `example.com.` ≠ `example.com`. | Two hosts that look identical are not |
| **port** | Default ports are erased on serialize. | `:8443` silently makes a different origin |
| **path** | Case-sensitive. `.` and `..` collapsed at parse time. `/a` ≠ `/a/`. | Trailing slash changes routing and resolution |
| **query** | Starts at first `?`. Order **and duplicates preserved**. Grammar is *not* defined by the URL spec. | `?a=1` vs `?a=1&` treated as different cache keys |
| **fragment** | Starts at first `#`. Never sent. Ends the server-visible URL. | Unencoded `#` in data truncates the request |

### Two values derived from the components

- **Origin** = scheme + host + port, with defaults filled in. This — not the host — is the
  security boundary for CORS, cookies, storage, `postMessage` and CSP. See `WEB.06.01`.
- **Request target** = path + query only. In HTTP/2 it is the `:path` pseudo-header. The fragment
  is *structurally* excluded, not stripped later.

---

## 3. What it drives

**Every fetch.** The URL is the sole input to `fetch()`, `<img src>`, `<script src>`, `import()`,
`EventSource`, `WebSocket`. Scheme picks the handler, host triggers DNS (`WEB.01.02`), port picks
the socket, path+query become the request target. When a request is wrong, read the URL first.

**Every route.** Two independent layers:

- *Server*: `/orders/42` → handler. The browser has no idea what the path means.
- *Client*: `history.pushState` + a router matching `location.pathname`. Real paths — but the
  server must rewrite unknown paths to `index.html`, or a refresh 404s.

**Every cache key.** Browser caches, CDNs and service workers key on the URL, often with query
normalization plus `Vary`. Hence `?utm_source=x` creates a second entry for identical bytes, and
reordered params are different keys unless normalised (`WEB.03.02`, `WEB.03.08`).

**Origin / security.** `http://` ≠ `https://`; subdomains differ; ports differ. The origin tuple
gates CORS, cookie scope, storage partitioning and `postMessage` targeting.

**Product surface.** Shareable deep links, analytics dimensions, canonical URLs and back/forward
behaviour are URL *design* decisions, usually made by accident.

---

## 4. Normalization

What parsing changes, and why string comparison misleads:

| Rule | Example |
|---|---|
| scheme + host lowercased | `HTTPS://Example.COM` → `https://example.com` |
| default port erased | `https://a.com:443` → `https://a.com`, `.port === ""` |
| dot-segments collapsed | `/a/./b/../c` → `/a/c` |
| empty path becomes `/` | `https://a.com` → pathname `/` |
| percent-encoding per component | space → `%20`; hex digits uppercased |
| IDN → punycode | `faß.example` → `xn--fa-hia.example` |
| IPv4 shorthand expanded | `https://0` → `https://0.0.0.0/` |

```js
new URL("HTTPS://Example.COM:443/a/./b/../c?q=a b#frag").href
// "https://example.com/a/c?q=a%20b#frag"

new URL("https://a.com").pathname    // "/"
new URL("https://a.com:443").port    // ""
```

Because parse→serialize is idempotent, the only safe equality test is:

```js
const same = new URL(a).href === new URL(b).href;
```

…and for security decisions, compare `.origin`, not `.host`.

**Practical length limits:** no spec limit. Real ceilings are roughly ~2 KB (legacy browsers) and
~8 KB (many servers and proxies). Long queries also depress cache hit rates and bloat logs.

---

## 5. Relative resolution

A relative URL is resolved against a base — the document URL, or the explicit base argument.

```js
new URL("cats", "https://example.com/animals/dogs").pathname   // "/animals/cats"
new URL("cats", "https://example.com/animals/dogs/").pathname  // "/animals/dogs/cats"
new URL("/cats", "https://example.com/animals/dogs").pathname  // "/cats"
new URL("../cats", "https://example.com/a/b/c").pathname       // "/a/cats"
new URL("//cdn.example.com/x.js", "https://site.com").href     // "https://cdn.example.com/x.js"
```

Three traps:

- **Trailing slash defines the base directory.** The last segment counts as a file, not a folder,
  without one. This is the root cause of most "it requested the wrong path" bugs.
- **Protocol-relative** (`//host/p`) inherits the page scheme. On an `http` page that is a silent
  downgrade; inside `new URL(v)` with no base it throws.
- **`https:foo.html` with a base** resolves as a path, not as a new origin:
  `new URL("https:foo.html", "https://example.org/")` → `https://example.org/foo.html`.

Inspect the *serialized* result — `new URL(candidate, location.origin).href` — because that string
is what will be fetched.

---

## 6. The fragment rule

The single most consequential fact in this concept: **everything after the first `#` is client-only.**

Two consequences, both common:

1. **Hash routing is invisible to the server.** `/#/orders/42` yields no server-side route, no
   per-path status code, no path in access logs, no SSR, and no crawlable distinct page. Analytics
   need explicit virtual pageviews. The upside: zero server config, instant client navigation.
2. **A literal `#` in data must be `%23`.** Otherwise the tail silently becomes a fragment and never
   arrives. Same for `?` and `&` unless they are meant as delimiters.

Smaller nuances that are worth stating because they contradict the naive reading:

- The fragment **does** persist in history entries and in the address bar.
- Browsers **carry the fragment across redirects**: if `Location:` has no fragment, the original one
  is inherited. So "never sent" does not mean "discarded".
- Browsers **strip** the fragment from the `Referer` header.
- Setting `location.hash` fires `hashchange` and adds a history entry, with **no network request**.
- `history.pushState` paths *are* server-visible — but require a server catch-all rewrite.

---

## 7. Query semantics

The URL Standard does not define "the query". `URLSearchParams` implements
`application/x-www-form-urlencoded`, which is a *different* grammar. That mismatch causes most
query bugs:

| Behaviour | Consequence |
|---|---|
| `+` decodes to space | Base64 or signed payloads corrupt in transit |
| `URL.search` encodes space as `%20`; `searchParams.toString()` as `+` | Same data, two serializations |
| `get()` returns the **first** value | Duplicates silently ignored |
| `?a` and `?a=` are indistinguishable | "Flag present" vs "flag empty" cannot be represented |
| Mutating `searchParams` re-serializes the whole query | A "no-op" edit rewrites `href` |

```js
new URL("https://example.com/?a=b ~").href            // "https://example.com/?a=b%20~"
new URL("https://example.com/?a=b ~").searchParams.toString()  // "a=b+%7E"

const p = new URLSearchParams("a=1&a=2");
p.get("a");      // "1"
p.getAll("a");   // ["1", "2"]
```

Rules:

- Build queries with `append()`, never by interpolating strings.
- Never round-trip a URL you intend to compare byte-for-byte.
- Strip unknown/tracking params at the edge if they are not part of your cache key.
- Treat param order as significant for signatures unless you canonicalise first.

---

## 8. Security seams

Parsing success is not safety. Four seams live in this concept:

1. **Userinfo spoofing.** `https://trusted.com@evil.com/` — the host is `evil.com`. Render the
   parsed `.host`, never the raw string, in any confirmation UI.
2. **Encoded separators.** `%2F` in a path may be decoded by the server into a path separator
   (route confusion, traversal); `%2E%2E` defeats naive filters. Validate *decoded* values.
3. **Scheme allowlist.** `javascript:`, `data:`, `blob:` and `file:` all parse successfully. For
   user-supplied URLs, allowlist `http:`/`https:` before assigning to `href`/`src`.
4. **Open redirect.** `?next=https://evil.com` after login is a URL-design vuln, not a router bug.
   Constrain to same-origin paths.

Related ownership: output encoding and CSP live in `SEC §2`; origin mechanics in `WEB.06.01`.

---

## 9. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Deep link 404s on refresh in an SPA | Client route has no server counterpart | Catch-all rewrite to `index.html`, or accept hash trade-offs |
| Analytics sees one page for every route | Hash routing; fragment never sent | `pushState` + SSR/prerender, or virtual pageviews |
| Server receives truncated data | Unencoded `#`, `&`, `?` or space | Build with `URL`/`URLSearchParams` |
| `+` becomes a space; payload corrupts | Form-encoding semantics | `append()` raw values; `%2B`; avoid `+` in query data |
| Cache hit rate near zero | Param order, tracking params, extra params | Normalise/strip at the edge; canonical URLs |
| "CORS error" blamed on the API | Origin mismatch (`http` vs `https`, `:8443`, subdomain) | Compare `url.origin` on both sides |
| Cookies vanish cross-origin | Wildcard origin with credentials, or `SameSite` | Echo exact origin; correct `SameSite`/`Domain` |
| Request went to the wrong host | Userinfo spoofing, or backslash parsing | Display parsed host; allowlist schemes |
| "Identical" URLs don't match in code | Case, default port, trailing slash | Compare `new URL(a).href` or components |

---

## 10. Diagnostics

1. **Network panel** — read the full request URL, then confirm what left the browser (fragment
   absent, query present).
2. **Console** — inspect `new URL(location.href)` field by field rather than eyeballing the string.
3. **Reproduce parsing** — `new URL(candidate, location.origin).href` is what will be fetched.
4. **Routing** — hard-refresh a deep link; don't only click around the client.
5. **Caching** — compare `curl -I` for `?a=1&b=2` vs `?b=2&a=1`; read `Cache-Control`/`Vary`.

---

## 11. Do / Don't

**Do**

- Build and manipulate with `URL` and `URLSearchParams`.
- Compare normalised `href` or components; compare `origin` for security.
- Keep path for identity, query for modifiers (filter, sort, page, tracking).
- Use `URL.canParse()` / `URL.parse()` when input is untrusted.
- Put shareable state in the URL (`DATA §5`).

**Don't**

- Concatenate query strings by hand.
- Trust a raw URL string for display or security decisions.
- Assume `/a` and `/a/`, or `a.com` and `a.com:443`, are the same.
- Put secrets or tokens in the query — they land in logs, `Referer` and history.
- Confuse "parses" with "safe".

---

## 12. Ownership and cross-links

| Concept | Owner |
|---|---|
| Origin tuple, SOP, CORS | `WEB.06.01`–`WEB.06.08` |
| Cache directives and CDN cache keys | `WEB.03.02`, `WEB.03.08` |
| Host → DNS resolution | `WEB.01.02` |
| Percent-encoding mechanics | `WEB.08.03` |
| URL as application state / deep linking | `DATA §5` |
| Referrer policy | `SEC §6` |

This file restates those themes only where the URL boundary is the cause of the bug; the owner's
copy wins on detail, and `SKILL.md` wins over both.

---

## 13. Folding back into the canonical line

If any of this belongs in `01-web-platform.md`, the compressed candidate is:

> `WEB.01.01` **URL anatomy** [P0] · Why: a URL is both the address the browser fetches and the
> identifier that routing, cache keys, origins and sharing key off — a wrong component is a wrong
> request, not a wrong response. Apply: scheme (protocol + special-scheme rules) · authority
> (userinfo, host/IDN, port with defaults erased) · path (case-sensitive, dot-segments resolved) ·
> query (order and duplicates preserved) · fragment (client-only); only path + query reach the
> server. Fails: hash route assumed to be a server route; unencoded `#`/`&` truncating a value;
> `?utm_*` fragmenting the cache; case or default-port mismatch diagnosed as a CORS bug.

Two changes to the existing line are substantive, not stylistic: **userinfo** is missing today, and
it is the only component with a built-in attack; and `"fragment never reaches the server"` needs the
redirect/history nuance to avoid the wrong inference that it is discarded.

---

## Sources

- WHATWG URL Standard — <https://url.spec.whatwg.org/>
- MDN, *What is a URL?* — <https://developer.mozilla.org/en-US/docs/Learn_web_development/Howto/Web_mechanics/What_is_a_URL>
- MDN, `URL` — <https://developer.mozilla.org/en-US/docs/Web/API/URL>
- MDN, `URLSearchParams` — <https://developer.mozilla.org/en-US/docs/Web/API/URLSearchParams>
- RFC 3986 (background only; browsers implement WHATWG)

---
---

# WEB.01.02 · DNS resolution order — expanded explanation

> Part B of the same companion file. **Non-normative.** The canonical one-liner lives in
> `01-web-platform.md`; this adds the mechanism, the cost model and the failure modes.

---

## At a glance

DNS turns a hostname into an IP address, and it is usually the **first** thing that happens on a
cold request — before TCP, before TLS, before a single byte of HTTP. Two different "orders" are
in play, and both cause bugs:

1. **Order of caches and servers**: connection reuse → browser host cache → OS resolver
   (`hosts` file, OS cache) → recursive resolver → root → TLD → authoritative.
2. **Order of returned addresses**: A vs AAAA, sorted by RFC 6724, raced by Happy Eyeballs.

Five things worth carrying away:

1. **A lookup is per hostname, not per URL.** Many requests to one origin share one lookup.
2. **A cache hit costs ~0 ms; a miss costs tens to hundreds of ms** before any bytes move.
3. **Every new origin is a new lookup.** Domain sharding is now a pure cost (`WEB.07.03`).
4. **TTL is a dial between failover speed and lookup count** — and resolvers may ignore it.
5. **`dns-prefetch` is cheap; `preconnect` is better** when you will actually connect (`WEB.01.07`).

---

## 1. What it is

DNS is a distributed, hierarchical, *cached* database: name → address (and other records). It is
not a lookup service you call once; it is a tree of authorities with caches at every level, so
"resolution order" is really "which cache answers first, and how stale may it be".

Three properties drive every frontend consequence:

- **Hierarchical delegation.** Root → TLD (`.com`) → authoritative (`example.com`). A cold lookup
  may walk all three.
- **TTL-based caching.** Every answer carries a lifetime. Caches at every layer honour it
  approximately, and some clamp it.
- **Name-based, not URL-based.** `https://a.com/x` and `https://a.com/y` share one resolution;
  `https://cdn.a.com/z` does not.

The whole point for this skill: DNS is *not* a backend concern. It sits on the critical path of
first paint, and frontend decisions (how many origins, which hints, what TTL) change its cost.

---

## 2. The resolution order

### 2.1 What happens for a single request

```
1. Existing connection?           ──► reuse socket, no lookup, no handshake   (WEB.01.05)
2. Browser host cache             ──► Chrome keeps its own; TTL-bound
3. OS stub resolver (getaddrinfo)
     a. hosts file                ──► /etc/hosts, C:\Windows\...\drivers\etc\hosts
     b. OS cache                  ──► Windows DNS Client · mDNSResponder · systemd-resolved/nscd
4. Recursive resolver             ──► ISP, corporate, or public (1.1.1.1, 8.8.8.8) / DoH / DoT
     a. its own cache             ──► usually answers here
     b. else iterate: root ──► TLD ──► authoritative
5. Answer returned, cached at each layer down to the browser
```

Consequences that follow directly from the diagram:

- **`hosts` beats DNS but not connection reuse.** If a socket is already open, editing `hosts`
  changes nothing until the socket closes.
- **A corporate VPN or split-horizon DNS** can make an in-house name resolve on one machine and
  fail on another. "Works on my machine" is often literally this.
- **A cache miss at the stub is not necessarily a miss at the recursive resolver** — and vice
  versa. Clearing your local cache does not clear Cloudflare's.
- **`localhost` is special-cased** and never hits the network; it resolves to loopback (and both
  families: `127.0.0.1` and `::1`).

### 2.2 Node and server-side nuance worth knowing

`dns.lookup()` uses the **OS** resolver, so it honours `hosts` and OS caching. `dns.resolve*()`
queries DNS **directly**, bypassing `hosts` and the OS cache. They can disagree, which explains
"my fetch works but my resolver test doesn't".

### 2.3 Two more orders people forget

- **Search domains.** A bare `api` may be expanded to `api.corp.example.com` using the resolver's
  search suffix list. In dev this turns a typo into a slow timeout rather than a fast failure.
- **Address selection order.** A hostname can return several A and AAAA records. Browsers do not
  simply take the first: they sort per **RFC 6724** (prefer matching address family and scope) and
  then race families with **Happy Eyeballs** (RFC 8305, ~250 ms head start for one family). A
  broken AAAA record therefore shows up as a *slow* site, not a broken one — the classic
  "IPv6 is enabled but not routable" symptom.

---

## 3. Record types that matter to a frontend

| Record | Meaning | Why you care |
|---|---|---|
| `A` | IPv4 address | The common answer |
| `AAAA` | IPv6 address | Broken ones cause Happy Eyeballs delay |
| `CNAME` | Alias to another name | Adds a lookup hop; not allowed at the apex |
| `ALIAS` / `ANAME` | Provider-flattened apex alias | The workaround for "no CNAME at apex" |
| `NS` | Delegation | Explains which authority answers |
| `SOA` | Zone authority + negative TTL | Controls how long **NXDOMAIN** is cached |
| `TXT` | Arbitrary text | Domain verification, SPF/DKIM/DMARC |
| `CAA` | Which CAs may issue certs | A mis-set CAA blocks certificate renewal |
| `HTTPS` / `SVCB` | ALPN, port, `ipv4hint`/`ipv6hint` | HTTP/3 discovery and connection hints (`WEB.07.04`) |

---

## 4. The cost model

| Situation | Typical added latency |
|---|---|
| Connection reused | 0 ms |
| Browser/OS cache hit | ~0–1 ms |
| Recursive resolver cache hit | ~5–40 ms |
| Cold lookup, warm authoritative | ~30–120 ms |
| Cold lookup, mobile network | 100–300 ms+ |
| Lookup + TCP + TLS on a new origin | 2–4 round trips before any HTML byte |

Rules that follow:

- **Collapse origins.** One origin for HTTP/2 costs one lookup and one handshake instead of six
  (`WEB.07.03`). Legacy sharding is now a tax.
- **Prefetch what you will use, not what you might.** `dns-prefetch` only resolves; `preconnect`
  also opens TCP and TLS. Browsers cap concurrent preconnects (order of ~6) and may drop
  `dns-prefetch` hints under load, so the critical origin should get `preconnect`, not just
  `dns-prefetch`.
- **Third parties are the expensive ones.** Analytics, tag managers, fonts and chat widgets each
  usually mean a new origin plus a lookup; a tag manager can pull in a dozen.
- **DNS + connection setup are additive.** Optimising TTFB (`WEB.01.08`) while paying 3 origins of
  setup is self-defeating.

---

## 5. TTL: the dial nobody tunes

| Setting | Upside | Downside |
|---|---|---|
| Long TTL (hours–days) | Fewer lookups, faster repeat visits, cheap | Slow failover, stale IPs, painful migration |
| Short TTL (30–300 s) | Fast failover and migrations | More lookups, more resolver load, rate limits |
| Very short (1–10 s) | Near-instant switching | Resolver hammering, some resolvers clamp upward anyway |

Facts to hold onto:

- **TTL is advisory.** Resolvers clamp it (floors of a few seconds are common), ignore it, or are
  overridden by ISP-level caches. You cannot guarantee propagation time.
- **Negative answers cache too.** After you create a missing record, an `NXDOMAIN` may persist for
  the SOA minimum TTL. Plan record creation *before* launch, not at launch.
- **Lowering TTL before a migration is a two-step operation**: lower it, wait at least the old
  TTL, then change the record. Doing both at once does nothing.
- **GeoDNS / anycast depend on DNS for routing quality.** The resolver's *location* decides which
  edge you get. DoH and public resolvers centralise that location, which can degrade geo-accuracy —
  a real trade-off behind "why am I getting a distant CDN node?".
- **CNAME chains add round trips** and each hop is another lookup.

---

## 6. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| New origin per asset; slow first paint | Legacy sharding → one lookup each | Single origin + HTTP/2; remove sharding |
| Site is *slow* for some users, not broken | Broken/unroutable AAAA; Happy Eyeballs penalty | Fix or remove the AAAA record; verify from a v6 network |
| Traffic still hits the old server after migration | TTL too high, or resolver clamped it | Lower TTL ≥ old TTL *before* the switch |
| Newly created subdomain still NXDOMAIN | Negative caching per SOA minimum | Create records ahead of time; raise/lower SOA deliberately |
| Resolver load warnings / throttling | TTL of seconds | Raise TTL; reduce origin count |
| In-house name fails only on some machines | VPN, split-horizon DNS, search suffix | Test with `resolvectl`/`Resolve-DnsName`; document suffixes |
| TLS renewal suddenly fails | `CAA` record excludes the CA | Update CAA before switching CAs |
| `dig` works, browser doesn't (or vice versa) | Browser/OS cache vs authoritative; or DoH bypass | Check `chrome://net-internals/#dns`; separate hint from reality |
| Disproportionate mobile latency | Cold lookup + handshake on cellular | `preconnect` the critical origin; reduce origins |

---

## 7. Diagnostics

```bash
# What the authority says (no local cache, shows the chain)
dig +trace example.com
dig example.com A; dig example.com AAAA

# What your configured resolver returns, with TTL
dig example.com            # look at the TTL column

# What the OS actually uses (honours hosts + cache)
nslookup example.com
```

```powershell
Resolve-DnsName example.com -Type A
Resolve-DnsName example.com -Type AAAA
Get-Content C:\Windows\System32\drivers\etc\hosts
ipconfig /displaydns
```

```text
Windows   ipconfig /flushdns
macOS     sudo dscacheutil -flushcache; sudo killall -HUP mDNSResponder
Linux     resolvectl flush-caches
Chrome    chrome://net-internals/#dns   (and #sockets)
```

In DevTools → Network, the **Timing** tab shows a *DNS Lookup* phase per request; `0` means cached
or reused. `curl -w "%{time_namelookup}\n" -o NUL -s https://example.com` isolates the lookup cost.

Remember that clearing a local cache proves nothing about the recursive resolver's cache — test
against the authority with `dig +trace` or `+short @8.8.8.8` when you need ground truth.

---

## 8. Do / Don't

**Do**

- Keep the number of origins small; prefer one origin with HTTP/2–3.
- `preconnect` the one or two origins on the critical path; `dns-prefetch` the rest.
- Lower TTL well before a migration, then raise it after.
- Create DNS records and certificates before launch, not during it.
- Verify AAAA from a real IPv6 network, not just A.

**Don't**

- Add `dns-prefetch` for origins the page never contacts — hints compete with the critical path.
- Assume TTL changes propagate instantly, or that everyone honours your TTL.
- Use CNAME at the apex and hope; use the provider's ALIAS/flattening.
- Debug DNS by clearing only the browser cache.
- Treat a slow site as a rendering problem before checking lookup and handshake timings.

---

## 9. Ownership and cross-links

| Concept | Owner |
|---|---|
| TCP + TLS handshake (the next phase) | `WEB.01.03` |
| Connection reuse / keep-alive | `WEB.01.05` |
| Resource hints (`preconnect`, `dns-prefetch`, `preload`) | `WEB.01.07` |
| TTFB | `WEB.01.08` |
| HTTP/2 multiplexing and the end of sharding | `WEB.07.03` |
| HTTP/3 and QUIC | `WEB.07.04` |
| Edge caching and PoP selection | `WEB.07.01` |
| Host parsing and IDN (what gets looked up) | `WEB.01.01` |

---

## 10. Folding back into the canonical line

> `WEB.01.02` **DNS resolution order** [P1] · Why: a cold lookup is often the first latency a
> request pays, and it gates every byte after it. Apply: reuse connections → browser host cache →
> OS resolver (`hosts` file + OS cache) → recursive resolver → root/TLD/authoritative; resolve
> per *hostname*, not per URL; `preconnect` critical origins, `dns-prefetch` for later ones; treat
> TTL as the failover-speed dial and lower it before migrations. Fails: one origin per asset adding
> a lookup each; unresolvable AAAA records surfacing as "slow" via Happy Eyeballs; high TTL leaving
> traffic on a decommissioned host; negative caching hiding a just-created record.

Two additions beyond the existing line are substantive: **negative caching / TTL-before-migration**
and **AAAA + Happy Eyeballs**, because both produce "slow" or "works for me" symptoms that the
current wording ("new origin per asset adds a lookup each time") does not predict.

---

## Sources

- RFC 1034 / RFC 1035 — domain names, resolution model, TTL semantics
- RFC 2308 — negative caching of DNS queries
- RFC 8305 — Happy Eyeballs v2
- RFC 6724 — default address selection
- MDN, `<link rel="dns-prefetch">` and `preconnect`
- web.dev, *Establish network connections early to improve perceived page speed*

---
---

# WEB.01.03 · TCP + TLS handshake — expanded explanation

> Part C of the same companion file. **Non-normative.** The canonical one-liner lives in
> `01-web-platform.md`; this adds the round-trip accounting, the TLS 1.2/1.3 difference, the
> `preconnect` mechanics, and the failure modes.

---

## At a glance

After DNS turns a hostname into an IP address (`WEB.01.02`), nothing of substance can move until
two handshakes finish: **TCP** opens a reliable byte stream, **TLS** locks it and proves the
server's identity. Both are paid **serially, per new connection**, and both are priced in round
trips (RTTs) — a unit mobile networks experience as 150–400 ms each.

Five things worth carrying away:

1. **TCP costs 1 RTT.** Three messages, one round trip: SYN → SYN-ACK → ACK.
2. **TLS 1.3 costs 1 RTT; TLS 1.2 costs 2.** Resumed TLS 1.3 can offer 0-RTT *early data*.
3. **A cold origin therefore costs DNS + 2–3 RTTs before the first HTTP byte.**
4. **Connections are pooled per origin.** Reuse costs 0 RTT; a new origin pays full price.
5. **`preconnect` does DNS + TCP + TLS early**, while the parser or user is still busy — it is
   the only hint that pays the whole handshake cost in advance (`WEB.01.07`).

---

## 1. What it is

Two different agreements, back to back, over the IP address from `WEB.01.02`:

| Handshake | Question it answers | Protects against | Cost |
|---|---|---|---|
| TCP (RFC 9293) | "Can we stream bytes reliably, in order?" | Loss, duplication, reordering | 1 RTT |
| TLS 1.3 (RFC 8446) | "Are you really this server, and can we talk privately?" | Eavesdropping, tampering, impersonation | 1 RTT (0 with resumption) |

TCP knows nothing about websites or secrets. TLS knows nothing about reliable delivery. The
combination is what `https://` actually means on the wire. Each new *connection* — not each
request — pays both. That single distinction drives every optimization in this section.

A **round trip** is the time for a packet to reach the server and the reply to return (the RTT,
often measured as time to first byte of a ping). Distance sets the floor: a server 5,000 km away
cannot answer in under ~50 ms one-way no matter how fast it is. This is why edge placement
(`WEB.07.01`) is a *latency* intervention, not a bandwidth one.

---

## 2. TCP: three messages, one round trip

```
Client                                   Server
  | --- SYN (seq=x) ------------------>  |
  | <-- SYN-ACK (seq=y, ack=x+1) ------  |
  | --- ACK (ack=y+1) ----------------->  |
  |                                      |   <-- connection open both ways
  | --- HTTP request ------------------>  |
```

- **SYN / SYN-ACK** agree on starting sequence numbers so lost or reordered packets can be
  detected and retransmitted. This reliability is TCP's whole value.
- The **ACK** can carry the first application bytes (HTTP request, or TLS ClientHello) — fast
  clients piggyback rather than wasting the trip.
- After this, **slow start** governs how quickly the sender may grow its congestion window, so
  early bytes on a fresh connection are paced conservatively, then ramp up.

The price is fixed: **1 RTT before the client can send anything the server will act on**, plus
retransmission delays if packets drop — on lossy mobile links, a single lost SYN can add a
second-scale timeout.

---

## 3. TLS: proving identity, agreeing secrets

TLS runs *inside* the TCP stream. Its two jobs:

1. **Authentication** — the server presents a certificate chain naming the host (matched against
   the URL's host, `WEB.01.01`); the client validates issuer trust, hostname (SAN), and expiry.
2. **Key agreement** — both sides derive fresh symmetric session keys using ephemeral Diffie-
   Hellman (ECDHE), giving **forward secrecy**: stealing today's key does not decrypt yesterday's
   recordings.

### TLS 1.2 — 2 RTTs

```
ClientHello ──────────────►
        ◄────────────── ServerHello, Certificate, ServerHelloDone
ClientKeyExchange, ChangeCipherSpec, Finished ──►
        ◄────────────── ChangeCipherSpec, Finished
```
The client waits for the certificate before it can send key material, so two full round trips
elapse. (A *resumed* TLS 1.2 session shortens this to 1 RTT.) TLS 1.2 also still permits RSA key
transport and CBC-mode ciphers — both retired in 1.3.

### TLS 1.3 — 1 RTT, resumption 0-RTT

```
ClientHello (+ key_share) ──────────────►
        ◄────────────── ServerHello, {EncryptedExtensions, Certificate, Finished}
Client {Finished} + HTTP request ──────►
```
The client *speculatively* includes a Diffie-Hellman share in its first message, so one round
trip suffices. Everything after ServerHello is encrypted, legacy ciphers are removed, and
downgrade protection is built in. On resumption (session ticket or PSK from a prior connection)
the client may send **0-RTT early data** with its first flight — fast, but replayable, so it is
only safe for idempotent requests (GET-class traffic, `WEB.02.01`).

| | TLS 1.2 | TLS 1.3 | TLS 1.3 resumed |
|---|---|---|---|
| Handshake RTTs after TCP connection | 2 (1 if resumed) | 1 | 0 for early data |
| Forward secrecy | optional (DHE/ECDHE only) | mandatory | mandatory |
| RSA key transport / CBC ciphers | permitted | removed | removed |
| Extensions and certificate confidentiality | cleartext | encrypted | encrypted |

Server-side prerequisites worth checking once: TLS 1.3 enabled at the edge, session resumption
tickets issued and accepted within their window, and OCSP stapling so the client need not fetch
revocation status itself.

---

## 4. The total bill for a new origin

Add the phases — they are serial, so they add:

```
DNS lookup (0 if cached) + TCP (1 RTT) + TLS (1–2 RTT) = first HTTP byte only after this
```

| Scenario | RTTs before first request byte | At 200 ms mobile RTT |
|---|---|---|
| Reused connection | 0 | 0 ms |
| New origin, DNS cached, TLS 1.3 | 1 (TCP) + 1 (TLS) = 2 | ~400 ms |
| New origin, DNS cached, TLS 1.2 | 1 + 2 = 3 | ~600 ms |
| New origin, cold DNS + TLS 1.2 | lookup + 3 | ~800 ms+ |
| New origin, HTTP/3 (QUIC integrates TLS 1.3) | 1 combined (0 resumed) | ~200 ms (0 resumed) |

Two readings of this table:

- **The reference line's "~1 s" is arithmetic, not pessimism:** six *fresh* origins at mobile
  RTTs, even run concurrently, contend for one radio, one CPU, and one congestion budget. The
  handshakes overlap in wall-clock but not for free — each still burns its own RTTs, crypto, and
  certificate validation before its first byte can flow.
- **Distance beats bandwidth.** Halving RTT (nearer edge) halves every handshake cost in the
  table simultaneously, which no amount of compression on the payload can do.

HTTP/3 deserves a note: QUIC folds the TCP handshake and TLS 1.3 into one integrated exchange
and puts streams on UDP, so there is no TCP head-of-line blocking and resumption is routinely
0-RTT — at the price of higher per-packet CPU and middlebox quirks (`WEB.07.04`).

---

## 5. Connection reuse: the zero-cost case

Browsers maintain a **connection pool keyed by origin** (scheme + host + port, subject to proxy
and certificate constraints). Consequences:

- **Same origin, later request → reuse, 0 RTT.** This is why one asset host beats six (`WEB.07.03`).
- **HTTP/1.1:** keep-alive is the default, but only ~6 parallel connections per origin, so many
  assets still queue. Servers closing idle connections early cause surprise re-handshakes.
- **HTTP/2:** one connection multiplexes many concurrent streams (`WEB.07.03`), and may even
  *coalesce* a second origin onto it if certificates and routing allow.
- **WebSockets and long-lived streams** hold their own connection; do not count them in page cost.
- **Redirects to a new origin restart the meter**: DNS + TCP + TLS again, plus the redirect RTT
  itself (`WEB.01.06`). A chain across origins is the most expensive way to cross a page.

The pool is also why **editing `/etc/hosts` or DNS does not affect an already-open socket**: the
connection is to an IP, not a name, until it closes (`WEB.01.02`).

---

## 6. `preconnect`: paying early instead of paying later

`<link rel="preconnect">` instructs the browser to perform DNS + TCP + TLS for an origin
*speculatively*, during parsing, so the cost overlaps with work the user was going to pay anyway.

| Hint | DNS | TCP | TLS | Use when |
|---|---|---|---|---|
| `dns-prefetch` | ✓ | — | — | origin *might* be used (`WEB.01.07`) |
| `preconnect` | ✓ | ✓ | ✓ | origin *will* be used on the critical path |

Limits that bite in practice:

- Browsers cap concurrent preconnects (order of ~6) and may trim idle speculative sockets; too
  many hints compete with the critical path and waste radio/battery on mobile.
- `crossorigin` matters: a preconnect without the CORS mode the eventual fetch needs may warm
  the wrong pool entry (notably for fonts and credentialed requests).
- Preconnecting a redirect target is wasted if the redirect changes it; preconnect the *final*
  origin.
- Third-party tags often connect to origins the page author never listed — audit the Network
  panel's initiator chain before hinting.

`preconnect` is a *scheduling* hint, not an optimization of the handshake itself: it moves the
2–3 RTTs off the critical path, it does not remove them.

---

## 7. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Slow first paint only on mobile; great on office WiFi | Many fresh origins: DNS + TCP + TLS per origin at high RTT | Collapse origins (§5); `preconnect` the critical one or two |
| Blank delay, then everything arrives at once | Handshakes serialise before first byte; nothing streams meanwhile | Fewer origins; enable TLS 1.3; HTTP/3 at edge |
| Intermittent multi-second stalls on 4G | Lost SYN/ClientHello; TCP retransmission timeout | Reduce origins; nearer edge; HTTP/3 avoids TCP retransmit coupling |
| Certificate error on one machine only | Clock skew, expired/mismatched cert, untrusted chain, wrong SAN host | Validate chain + hostname; check device clock; renew and match SAN |
| Renewal fails after CA switch | CAA record excludes the new CA (`WEB.01.02` records) | Update CAA before switching certificate authority |
| `preconnect` hints help nothing | Wrong `crossorigin` mode, hinted origin never used, or redirect changed target | Match eventual fetch mode; hint final critical origin only |
| Handshake slow on a fast link | Server CPU-bound crypto, long cert chain, no OCSP stapling, no resumption | Short chain, stapling, session tickets, edge termination |
| Reused-looking requests re-handshake each time | Pool key mismatch: port/subdomain differs, or server closes idle connections | One origin; raise keep-alive timeouts upstream |
| Downgrade/mixed-content warnings | HTTP origin loading https-only resources, or vice versa | Single scheme per origin; fix mixed content |

---

## 8. Diagnostics

DevTools → Network → select a request → **Timing** tab separates the phases this entry prices:

```
DNS Lookup ── Initial connection (TCP) ── SSL handshake (TLS) ── Waiting (TTFB) ── Content download
```

- `0 ms` DNS Lookup = cached or reused (`WEB.01.02`).
- `SSL handshake` duration ≈ TLS RTTs × measured RTT; `Waiting` is server think time (`WEB.01.08`).

Shell timing (Windows curl.exe and POSIX curl alike):

```powershell
curl.exe -o NUL -s -w "dns=%{time_namelookup} tcp=%{time_connect} tls=%{time_appconnect} ttfb=%{time_starttransfer} total=%{time_total}`n" https://example.com
```

- `time_connect` = DNS + TCP established.
- `time_appconnect` = TLS handshake complete. Subtract for the TLS share.
- `time_starttransfer` = first byte; the gap from `time_appconnect` is server time.

Certificate and protocol inspection:

```bash
openssl s_client -connect example.com:443 -servername example.com </dev/null
# Verify: Protocol (TLSv1.3), Cipher, subject/SAN match, issuer chain, expiry
```

```powershell
Test-NetConnection example.com -Port 443   # TCP reachability only — proves nothing about TLS
```

Chrome internals: `chrome://net-internals/#sockets` (pool state) and `#events` (handshake trace
per socket) distinguish "no connection", "reconnecting", and "TLS alert" failures.

Server TLS alerts to know by signature: `handshake_failure` (no common cipher/protocol),
certificate expired / not trusted / hostname mismatch, and `protocol_version` (client too old).
Read the alert before touching application code — the request never reached the app.

---

## 9. Do / Don't

**Do**

- Reuse connections: one origin where possible; HTTP/2 multiplexing; HTTP/3 at the edge.
- Enable TLS 1.3 with session resumption; keep chains short; staple OCSP.
- `preconnect` only the one or two origins on the critical path (with correct `crossorigin`).
- Place TLS termination near users (edge) to cut RTT — distance is the multiplier on every row.
- Avoid cross-origin redirect chains; they re-pay DNS + TCP + TLS per hop.

**Don't**

- Scatter assets across origins for "parallelism" — that argument died with HTTP/2.
- Preconnect every third party; speculative sockets compete with real work.
- Send non-idempotent requests as TLS 0-RTT early data (replay risk, `WEB.02.01`).
- Debug a TLS alert in application code; the app never saw the request.
- Treat a fast office-WiFi measurement as a mobile verdict — RTT is the variable that matters.

---

## 10. Ownership and cross-links

| Concept | Owner |
|---|---|
| DNS lookup before connecting (incl. `dns-prefetch`) | `WEB.01.02`, `WEB.01.07` |
| Keep-alive and connection reuse mechanics | `WEB.01.05` |
| Redirect cost per hop / origin switching | `WEB.01.06` |
| Origin tuple that keys the connection pool | `WEB.01.01`, `WEB.06.01` |
| HTTP/2 multiplexing, HTTP/3 and QUIC | `WEB.07.03`, `WEB.07.04` |
| Edge placement / PoP proximity | `WEB.07.01` |
| Idempotency safety for 0-RTT early data | `WEB.02.01` |
| TTFB measurement after connect | `WEB.01.08` |

---

## 11. Folding back into the canonical line

> `WEB.01.03` **TCP + TLS handshake** [P1] · Why: each new connection costs 1–3 round trips
> before the first application byte — TCP 1 RTT, TLS 1.2 2 RTTs, TLS 1.3 1 RTT (resumed 0-RTT
> early data for safe methods only) — and mobile RTTs make each trip worth 150–400 ms. Apply:
> pool and reuse per origin, enable TLS 1.3 with resumption, terminate TLS near users at the
> edge, `preconnect` (DNS+TCP+TLS) only the critical origins with the right `crossorigin`.
> Fails: six fresh origins on mobile adding ~1 s before any byte flows; cross-origin redirect
> chains re-paying the handshake per hop; expired/mismatched certificates surfacing as
> application errors; preconnecting origins the page never uses.

One addition beyond the existing line is load-bearing: **the TLS 1.2-vs-1.3 RTT difference and
0-RTT replay constraint**, because "enable TLS 1.3" without the early-data caveat invites an
unsafe retry pattern, and without resumption it forfeits half its benefit.

---

## Sources

- RFC 9293 — Transmission Control Protocol (three-way handshake, retransmission)
- RFC 8446 — The Transport Layer Security Protocol Version 1.3 (1-RTT, 0-RTT, forward secrecy)
- RFC 9000 / RFC 9114 — QUIC and HTTP/3 (integrated handshake)
- RFC 9110 — HTTP semantics (connection management background)
- MDN, `<link rel="preconnect">` and HTTP connection pooling notes
- web.dev, *Establish network connections early to improve perceived page speed*

---
---

# WEB.01.04 · Request/response cycle — expanded explanation

> Part D of the same companion file. **Non-normative.** The canonical one-liner lives in
> `01-web-platform.md`; this adds the anatomy of one HTTP exchange, how to read it in DevTools
> and curl, and the debugging discipline the concept exists to teach.

---

## At a glance

Everything before this point — URL parsing (`WEB.01.01`), DNS (`WEB.01.02`), TCP + TLS
(`WEB.01.03`) — exists to deliver **one request** and receive **one response**. That pair is the
unit of all network debugging: a browser never fails in the abstract, it fails on a specific
request line, with specific headers, at a specific point in the timing waterfall.

Five things worth carrying away:

1. **A request has four parts**: request line (method + target), headers, blank line, body.
2. **A response mirrors it**: status line (code + reason), headers, blank line, body.
3. **Read the request you sent before blaming the response you got.** Half of "API bugs" are
   wrong-payload bugs.
4. **Timing splits the cycle into phases** — DNS, connect, TLS, send, wait (TTFB), download —
   and each phase points at a different owner.
5. **A received response and a failed request are different universes.** 4xx/5xx means the server
   answered; DNS/TLS/CORS failures mean the answer never became readable. Do not debug them
   with the same tool.

---

## 1. What it is

HTTP is a **request/response protocol**: the client speaks first, the server answers once, and
the exchange is complete. There is no server-initiated speech in plain HTTP (that is what
WebSockets and server-sent events add, `DATA §6`).

```
Client (browser)                                  Server
  |                                               |
  |   GET /shoes?color=red HTTP/2                 |
  |   Host: example.com                           |
  |   Accept: application/json                    |
  |                                               |
  |                       process, query database |
  |                                               |
  |   HTTP/2 200 OK                               |
  |   Content-Type: application/json              |
  |   Cache-Control: max-age=60                   |
  |                                               |
  |   {"items":[...]}                             |
```

In HTTP/2 and HTTP/3 the text form becomes frames and pseudo-headers under the hood, but the
logical anatomy — start line, headers, body — is identical, and DevTools always presents it in
the classic text form. Learn the text form; it is what every tool shows you.

---

## 2. Anatomy of a request

```
POST /api/orders HTTP/2
Host: api.example.com
Content-Type: application/json
Authorization: Bearer eyJ…          ← header: instruction + credential
Idempotency-Key: 9c2f…              ← header: retry-safety token (WEB.02.08)

{"itemId": 42, "qty": 2}            ← body: the payload, after the blank line
```

| Part | Meaning | Frontend relevance |
|---|---|---|
| **Method** | Verbs: GET, POST, PUT, PATCH, DELETE… | Decides safety/idempotency and retry behaviour (`WEB.02.01`) |
| **Target** | Path + query only — never scheme, host, or fragment (Part A) | What is actually asked for; fragment bugs hide here |
| **Version** | HTTP/1.1, /2, /3 | Negotiated at connect time; affects multiplexing |
| **Headers** | `Name: value` lines — instructions about the body and the channel | `Content-Type` tells the server how to read the body; `Authorization`, `Accept`, `Origin` drive auth, negotiation, CORS |
| **Body** | Payload for POST/PUT/PATCH; usually absent for GET/HEAD | JSON, form fields, file upload. Mismatched `Content-Type` = unreadable payload |

Two rules that explain most payload bugs:

- **The server reads the body according to `Content-Type`, not according to your intentions.**
  Sending JSON with `text/plain` (the `fetch()` default for a string body) is the classic trap:
  the request leaves correctly-shaped, arrives unreadable.
- **`fetch()` forbids certain headers** (the forbidden header list): the browser sets `Host`,
  `Origin`, `Connection`, cookies-by-HttpOnly etc. itself. Reading a forbidden header back in
  JavaScript returns nothing — that is policy, not an API failure (`WEB.03.01`).

---

## 3. Anatomy of a response

```
HTTP/2 201 Created
Location: /api/orders/42
Content-Type: application/json
Cache-Control: private, max-age=30

{"id": 42, "status": "created"}
```

| Part | Meaning | Frontend relevance |
|---|---|---|
| **Status code** | 3-digit verdict: 2xx ok, 3xx redirect, 4xx caller fault, 5xx server fault | Drives UI branch (`WEB.02.03`–`WEB.02.04`); specific codes have specific meanings (409 conflict ≠ generic error) |
| **Reason phrase** | Human text (`OK`, `Not Found`) | **Not data.** Never parse it; branch on the numeric code |
| **Headers** | Server instructions: cache, content type, cookies to store, CORS permission | `Set-Cookie`, `Cache-Control`, `Access-Control-Allow-Origin`, `Retry-After` are all read by the browser, not your code |
| **Body** | The payload: HTML, JSON, image bytes | `Content-Type` says how to interpret it; mismatches corrupt silently downstream |

**Headers are control channel; body is cargo.** Most debugging confusion comes from reading
only the cargo. A `200` with `Cache-Control: no-store` and a `200` with `max-age=3600` are the
same body with completely different futures (`WEB.03.02`).

Error responses deserve their own contract: a well-formed error body carries a stable machine
code, a human message, optional field detail, and a retryable flag (`WEB.02.09`). If the body is
just `"error": true`, the UI is forced to invent copy — fix the contract, not the toast.

---

## 4. The cycle in phases (timing)

DevTools' Timing tab and curl's `-w` variables name the same phases. Each phase has a different
likely owner, which is exactly why the cycle is a debugging instrument:

```
Queueing → DNS lookup → Initial connection (TCP) → SSL handshake (TLS)
        → Request sent → Waiting for server response (TTFB) → Content download
```

| Phase | What is happening | If it is slow / fails, look at |
|---|---|---|
| Queueing | Browser waiting for a free connection slot (HTTP/1.1 limits, §Part C) | Too many origins/assets; server priority hints |
| DNS lookup | Name → number (`WEB.01.02`) | `0 ms` = cached/reused; large = resolver or TTL problem |
| Initial connection | TCP handshake (`WEB.01.03`) | Distance/RTT, packet loss on mobile |
| SSL handshake | TLS handshake + cert validation (`WEB.01.03`) | TLS version, chain length, server crypto CPU |
| Request sent | Uploading request headers/body | Oversized payload, slow uplink (large POST on mobile) |
| Waiting (TTFB) | Server processing: app code, database, upstream calls | Server/edge profiling (`WEB.01.08`); client cannot fix think time |
| Content download | Body streaming to browser | Payload size, compression (`WEB.07.02`), slow connection |

**TTFB** (time to first byte) deserves its reputation: it contains server think time plus every
handshake before it. Optimising the client while TTFB is 800 ms is invisible work (`WEB.01.08`).

Rule of thumb pairing phase → owner keeps teams honest: DNS/connect/TLS phases are
*network/delivery* problems; Waiting phase is a *server* problem; download phase is a
*payload/delivery* problem. Fixing another team's phase with your code never works.

---

## 5. How to read one cycle (the discipline)

Follow this order every time, before editing any code:

1. **Reproduce, then find the request.** Network panel → filter by type/name → click the exact
   row. Eyeballing the page is not evidence; the row is.
2. **Read the request you actually sent.** Method, full URL (path + query; fragment absent is
   normal), Payload tab, Request Headers. Compare against what the API contract expects —
   especially `Content-Type` and body shape.
3. **Read the status and headers.** Code first (2xx/3xx/4xx/5xx decides the conversation),
   then `Content-Type`, `Cache-Control`, `Set-Cookie`, `Location`, CORS headers.
4. **Read the body.** Preview (parsed) for humans, Response (raw) for truth. Pretty-printing
   can hide truncation; raw cannot lie.
5. **Read the timing.** Which phase dominates? (§4 table.) A 2 s Waiting phase with instant
   download is a server story, full stop.
6. **Follow redirects explicitly.** Check "Preserve log" and look for 3xx rows; each hop is a
   new cycle with possibly a new origin (`WEB.01.06`). Confirm the method survives where it
   must (307/308 preserve; 301/302 historically rewrite POST to GET).
7. **Export evidence.** Copy as cURL, or save HAR. A bug report with HAR attached ends
   guesswork in one exchange instead of ten.

The anti-pattern this entry exists to kill: **changing UI code on a symptom without opening the
request.** A generic toast that swallows 401, 409, and 422 into one message guarantees the team
will "fix" the wrong layer repeatedly.

---

## 6. Failure taxonomy: where in the cycle it broke

Not all failures are HTTP failures. Locate the break before choosing a tool:

| Failure point | What user/code sees | Evidence | Usual owner |
|---|---|---|---|
| Invalid URL (parse) | `TypeError` from `new URL`, fetch never sends | Console error before Network row exists | Client code (`WEB.01.01`) |
| DNS failure | `ERR_NAME_NOT_RESOLVED`, page never loads | Timing: DNS phase fails; no connecting | DNS/hosting (`WEB.01.02`) |
| TCP/TLS failure | `ERR_CONNECTION_REFUSED`, cert warning page | Timing: connect/TLS phase; `openssl s_client` alert | Server cert/config (`WEB.01.03`) |
| Timeout / reset | Request sent, no response, retry-or-hang | Waiting phase stalls; server logs silent | Network path or server hang |
| **CORS blocked read** | Console "blocked by CORS policy"; fetch promise rejects as TypeError | Request row present with timing; response exists on server, browser withholds it | Cross-origin config (`WEB.06.03`) — **not** server-down |
| HTTP 4xx | Response received; status 401/403/404/409/422/429 | Status + error body in Preview | Caller/auth/validation (`WEB.02.04`) |
| HTTP 5xx | Response received; 500/502/503 | Status + body; check `Retry-After` on 503/429 | Server (`WEB.02.03`) |
| 200 but wrong body | UI breaks on parsed data | Raw Response vs expected schema; `Content-Type` mismatch | Contract drift either side |
| Stale 200 (cache) | Old data despite server fix | `Cache-Control`/`ETag` headers; 304 rows; disable-cache changes result | Cache config (`WEB.03.02`) |

The single most misdiagnosed row is CORS: the browser received the response and *refused to
hand it to JavaScript*. The server is frequently healthy; the fix is response headers
(`Access-Control-Allow-Origin` echoing the exact origin when credentialed, `WEB.06.05`), not
server code. Curl succeeding where fetch fails is the signature — curl has no same-origin policy.

---

## 7. Reading it from the shell (curl)

```powershell
# Full conversation, both directions (the manual Network panel)
curl.exe -v https://api.example.com/api/orders

# Headers only — enough for status, cache, cookie, CORS questions
curl.exe -I https://api.example.com/api/orders

# Phase timings (same phases as DevTools Timing tab)
curl.exe -o NUL -s -w "dns=%{time_namelookup} tcp=%{time_connect} tls=%{time_appconnect} ttfb=%{time_starttransfer} total=%{time_total} code=%{http_code}`n" https://example.com
```

```bash
curl -v https://api.example.com/api/orders        # -v = request/response headers + progress
curl -I https://api.example.com/api/orders        # -I = HEAD, headers only
curl -o /dev/null -s -w "%{http_code} %{time_total}\n" https://example.com
```

From JavaScript, the same evidence is reachable programmatically:
`response.status`, `response.headers.get('content-type')`, `response.ok` (2xx only — a 404 is a
*successful fetch* with an error status; `fetch` rejects only on network-level failure, never on
HTTP status). Forgetting that last fact is a rite of passage: `await fetch(...)` resolving does
not mean the call succeeded.

---

## 8. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| "API is broken", curl works, app doesn't | CORS read-block, or `Content-Type` body mismatch on fetch side | Compare headers in both tools; set `Content-Type: application/json` on POST bodies |
| Every error shows same generic toast | Client branches on `!response.ok` only; 401/409/422/429 collapsed | Branch on status + error-body code (`WEB.02.04`, `WEB.02.09`) |
| Server says body empty, client "sent" JSON | `fetch(stringBody)` without JSON content-type; server ignores `text/plain` body | Set header explicitly; verify in Payload tab |
| Fix deployed, users still see old data | Cache serving stored response (`max-age`, CDN, SW) | Read `Cache-Control`/`Vary`; version assets; check 304s (`WEB.03.02`) |
| Refresh after login loses session | `Set-Cookie` attributes reject storage (SameSite/Domain/`Secure` on http) | Inspect Set-Cookie line in response headers (`WEB.03.05`) |
| POST becomes GET after redirect, data vanishes | 301/302 rewriting method on redirect | Use 307/308 for method-preserving redirects (`WEB.01.06`) |
| Works in Postman, fails in app | Postman sends no `Origin`/cookies, disables SOP; headers differ | Reproduce in browser Network panel; copy-as-cURL from the failing row |
| Page "loads" but body is HTML error page | 200 from a SPA fallback rewrite, orinterstitial/login HTML served for API path | Check `Content-Type` + raw body, not just status |

---

## 9. Do / Don't

**Do**

- Open the Network row before touching code: request, status, headers, body, timing — in that order.
- Branch UI on numeric status + stable error code, never on reason-phrase text.
- Check `Content-Type` both directions whenever a body "doesn't parse".
- Use Timing phase to assign the problem to DNS / connect / TLS / server / payload before assigning people.
- Capture HAR or copy-as-cURL evidence for bug reports.

**Don't**

- Treat `fetch()` resolving as success — check `response.ok` / status.
- Debug errors from the toast message; the toast is downstream of evidence.
- Assume the server never answered because JavaScript saw a TypeError (CORS, §6).
- Parse the reason phrase, or branch on body shape without checking status first.
- Guess at cache behaviour without reading `Cache-Control` and the 304s.

---

## 10. Ownership and cross-links

| Concept | Owner |
|---|---|
| URL parsing that forms the request target | `WEB.01.01` |
| DNS phase of timing | `WEB.01.02` |
| TCP/TLS phases of timing | `WEB.01.03` |
| Methods, idempotency, safe methods | `WEB.02.01`, `WEB.02.02` |
| Status families and specific codes as UI contract | `WEB.02.03`, `WEB.02.04` |
| Error body contract (`code`, `message`, `field`, `retryable`) | `WEB.02.09` |
| Header categories, forbidden headers, cache directives | `WEB.03.01`, `WEB.03.02` |
| CORS preflight and credentialed-origin rules | `WEB.06.03`–`WEB.06.05` |
| Redirect semantics per hop | `WEB.01.06` |
| TTFB and server think time | `WEB.01.08` |
| Realtime alternatives when request/response is the wrong shape | `DATA §6` |

---

## 11. Folding back into the canonical line

> `WEB.01.04` **Request/response cycle** [P0] · Why: it is the unit of all debugging — every
> failure is located somewhere in one request line, its headers, its body, or its timing
> phases. Apply: read status, headers, body, and timing in DevTools (or `curl -v`) **before**
> touching code; check the request you sent (method, target, `Content-Type`, payload) before
> blaming the response; split timing into DNS / connect / TLS / waiting / download and assign
> the phase an owner. Fails: guessing at a symptom without checking the actual response;
> collapsing 401/409/422/429 into one generic toast; blaming the server for a CORS-blocked
> read the browser withheld.

One addition beyond the existing line is load-bearing: **request-side verification** ("check
what you sent"). The original wording emphasises reading the response; in practice the majority
of payload, content-type, and auth failures are visible only on the request side of the same row.

---

## Sources

- RFC 9110 — HTTP Semantics (message anatomy, status codes, field semantics)
- RFC 9112 — HTTP/1.1 (wire format: start-line, headers, body framing)
- MDN, *HTTP overview* and *Using Fetch* (response.ok semantics, forbidden headers)
- MDN, *HTTP caching* and DevTools Network reference (Timing phases, HAR)
- web.dev, *Establish network connections early* (timing-phase budgets)

---
---

# WEB.01.05 · Keep-alive and connection reuse — expanded explanation

> Part E of the same companion file. **Non-normative.** The canonical one-liner lives in
> `01-web-platform.md`; this adds how pooling works, where the time is saved, timeout tuning,
> the per-request-agent trap, and the failure modes.

---

## At a glance

`WEB.01.03` priced a new connection at DNS + 1–3 RTTs. **Reuse prices the next request at 0
RTTs of setup.** Keep-alive is simply the decision, made by all parties, to leave the socket
open between requests so the pool can serve the next request from it.

Five things worth carrying away:

1. **Pooling is per origin.** Scheme + host + port is the pool key; a new origin always pays.
2. **HTTP/1.1 made persistence the default** and capped parallelism (~6 connections/origin).
3. **HTTP/2 made one connection sufficient** by multiplexing streams over it.
4. **Reuse is a timeout negotiation.** Idle sockets die at the *shortest* timeout on the path;
   mismatched timeouts produce a distinctive race error, not random flakiness.
5. **In server code, reuse is a code-shape decision.** A fresh agent/client per request throws
   the pool away before any network question is asked.

---

## 1. What it is

Keep-alive (HTTP/1.1 persistence, RFC 9112 §9.3) means: after a response completes, client and
server keep the TCP connection open instead of closing it, ready for the next request.

| | Connection closed per request | Connection reused |
|---|---|---|
| DNS lookup | paid unless cached | skipped (already connected) |
| TCP handshake | 1 RTT every time | 0 |
| TLS handshake | 1–2 RTTs every time | 0 |
| Congestion window | slow start every time | already ramped |
| Mobile radio | promoted out of idle every time | stays warm during activity |

The saving is therefore not one phase but **all of them at once** — most visibly on high-RTT
links, where Part C's table turns a reused request from ~400 ms of setup into immediate send.

History in one paragraph: HTTP/1.0 closed by default (`Connection: keep-alive` was an opt-in
extension), so a page with 40 images paid 40 handshakes and developers invented domain sharding
to parallelise the pain. HTTP/1.1 flipped the default to persistent, browsers capped concurrent
connections per origin (~6, a defence against monopolising a server), and sharding's rationale
evaporated — HTTP/2 then removed the cap from the inside by multiplexing (§3).

---

## 2. How pooling works in a browser

The browser maintains a **connection pool** (Part C, §5). On each request it:

1. Computes the pool key: **origin** (scheme + host + port), plus constraints such as proxy,
   TLS requirements, and HTTP version support.
2. Looks for an idle pooled connection for that key. Found → send immediately (0 setup RTTs).
3. Not found, under the per-origin limit → open a new connection (pay Part C's full bill), or
   queue behind existing ones (visible as **Queueing** in DevTools Timing, Part D §4).
4. On completion, returns the connection to the pool instead of closing it, subject to idle
   timeout and server `Connection: close` instructions.

Properties worth internalising:

- **Reuse is invisible in application code.** `fetch()` does not expose sockets; you observe it
  only through timing (no DNS/connect/TLS phases) and through `chrome://net-internals/#sockets`.
- **`preconnect` (Part C §6) is pool priming**: it creates the pooled entry early. If the entry
  idles past timeout before use, the priming is lost — hints must be close in time to their use.
- **HTTP/2 coalescing** can serve a second origin from an existing connection when the two
  origins share an IP and the certificate covers both. Same pool, fewer handshakes — but only
  when the conditions genuinely hold.
- **WebSocket/SSE connections are held**, not returned to the HTTP pool; a chatty socket is a
  feature, an accidentally-held fetch response body is a pool leak (unconsumed bodies can pin
  connections in some clients).

---

## 3. HTTP/1.1 vs HTTP/2 vs HTTP/3 reuse

| | HTTP/1.1 persistent | HTTP/2 multiplexed | HTTP/3 (QUIC) |
|---|---|---|---|
| Connections per origin needed | up to ~6 in parallel | 1 | 1 |
| Parallel requests on one connection | no — sequential per socket, pipelining deprecated | yes — interleaved frames/streams | yes — independent streams |
| Setup paid per pool entry | TCP 1 RTT + TLS 1–2 RTTs | same, once | integrated handshake, 1 RTT (0 resumed) |
| Loss on one stream | stalls only its socket's queue | **TCP head-of-line blocking**: one lost packet stalls all streams on the connection | independent streams; loss stalls only its own stream |
| Idle-keep-alive behaviour | socket held open, timeout applies | connection held for streams; settings may close idle | connection ID survives network change (Wi-Fi → mobile) |

Two lessons:

- **HTTP/2's reuse win is structural**: the per-origin connection cap that forced sharding and
  queueing disappears because streams share one socket. This is the correct citation for
  "one origin is enough" (`WEB.07.03`).
- **HTTP/2 moved the bottleneck, HTTP/3 removed it**: multiplexing over TCP still serialises
  retransmission at the packet layer. QUIC's per-stream recovery is why lossy mobile links
  benefit disproportionately (`WEB.07.04`).

---

## 4. Timeouts: the negotiation nobody sees

Every party on the path enforces its own idle timeout, and the **effective timeout is the
minimum**:

```
Browser pool idle timeout  vs  CDN/LB idle timeout  vs  Origin server keep-alive timeout
        └────────────────── effective lifetime = shortest ──────────────────┘
```

Typical values vary widely (a few seconds to several minutes) and are all configurable —
Apache's `KeepAliveTimeout`, nginx's `keepalive_timeout`, cloud load-balancer idle timeouts.
Consequences:

- **Too short upstream:** edge re-handshakes to origin per request even though the
  browser-to-edge leg reused perfectly. Symptom: fast client timing, slow server-side timings.
- **Too long everywhere:** pooled sockets accumulate (file descriptors, memory, NAT table
  entries), and dead-but-unclosed connections linger — clients discover death only by writing
  to them (§5 race).
- **Servers may also cap requests per connection** (`MaxKeepAliveRequests` and equivalents) and
  close politely after N requests. Clients must treat this as normal, not as an error.

Tuning rule: make each downstream timeout **longer** than the one upstream of it, so the
client learns of closure from the server's FIN rather than discovering it mid-request. And
size proxy upstream pools explicitly — nginx, for example, reuses upstream connections only
when an upstream block declares `keepalive N;`, otherwise every proxied request is a fresh
upstream handshake regardless of client behaviour.

---

## 5. The stale-socket race (the signature failure)

The classic keep-alive bug, and the reason clients implement one automatic retry:

1. Client pools an idle socket believed open.
2. Server (or a middlebox) already closed its side after its shorter timeout; client has not
   processed the FIN yet.
3. Client writes the next request into the half-dead socket.
4. Server side is gone → connection reset / empty reply / `socket hang up`.

It looks like random flakiness but is deterministic given the timeout gap. Correct handling:

- **Retry once** when the failure occurs on a *reused* connection before any response bytes —
  the request never reached application logic.
- Retry automatically only for **idempotent** methods (GET/HEAD/PUT/DELETE, `WEB.02.01`), or
  with an idempotency key on unsafe writes (`WEB.02.08`). Blindly retrying a POST can double-apply.
- **Prevention beats retry:** align timeouts (§4) so closure is learned passively (FIN read at
  pool checkout), not actively (reset after write).

---

## 6. Connection churn: per-request agents and clients

The server-to-server version of the same trap, and the failure named in the canonical line. In
Node.js terms:

```javascript
// ✗ churn: new agent per request → new pool → DNS+TCP+TLS per request
for (const url of urls) {
  const agent = new http.Agent({ keepAlive: true });   // pool created, used once, discarded
  await fetchVia(url, { agent });
}

// ✓ reuse: one shared agent for the process lifetime
const agent = new http.Agent({ keepAlive: true, maxSockets: 50 });
for (const url of urls) await fetchVia(url, { agent });
```

Generalisation beyond Node: constructing a new HTTP client/agent per request (or a new
`HttpClient` per call in .NET-style stacks, known to exhaust sockets because discarded clients
hold connections until GC) defeats pooling at the code layer. Modern runtimes have moved the
default toward reuse — Node's global `fetch` (Undici) pools by default, and Node 19+ raised the
global HTTP agent's keep-alive — but explicit per-request agents still override that.

Sizing a shared pool is a deliberate choice:

- `maxSockets` / pool connections per origin caps parallelism and protects upstreams.
- Excessive pool size + long idle timeout exhausts file descriptors (`EMFILE`) under load.
- Monitoring pool stats (Undici `pool.connected`, `pool.waiting`) is the server-side twin of
  DevTools' Queueing phase.

---

## 7. Cost model

| Situation | Setup RTTs before request bytes |
|---|---|
| Reused pooled connection | **0** |
| New connection, DNS cached, TLS 1.3 | 2 (TCP + TLS) |
| New connection, DNS cached, TLS 1.2 | 3 |
| Cold DNS + TLS 1.2 | lookup + 3 |
| Preconnected, still within idle timeout | 0 (paid earlier, off critical path) |
| Preconnected, already expired | full price again |

The honest trade-off: keeping connections warm is not free on mobile. Each warm idle connection
can hold the radio in a high-power state (the RRC tail), costing battery and data. HTTP/2's
one-connection model is partly an energy optimisation: many idle HTTP/1.1 sockets are the worst
of both worlds. Reuse aggressively *within* activity; let pools go cold between sessions.

---

## 8. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Every API call pays full TCP+TLS despite same origin | Per-request agent/client discards pool (§6), or `Connection: close` upstream | One shared agent/client per process; remove close headers |
| Random `socket hang up` / `ECONNRESET` on pooled requests | Stale-socket race: server idle timeout < client pool timeout (§5) | Align timeouts downstream-longer; retry once on reused-connection failure (idempotent only) |
| Fast client timing, slow total, upstream logs show many connects | Proxy/LB not keeping alive to origin (no upstream pool) | Enable upstream keep-alive pool; set LB idle timeout above origin's |
| `EMFILE` / too many open files under load | Pool too large + idle timeout too long; sockets leak via unconsumed bodies | Cap pool (`maxSockets`), shorten idle timeout, drain response bodies |
| Requests queue with fast network (Queueing phase large) | HTTP/1.1 per-origin cap (~6) saturated by assets/long requests | HTTP/2 multiplexing; prioritise critical resources; fewer long-held responses |
| Preconnect warmed, first request still pays handshake | Speculative socket expired (idle timeout) or wrong `crossorigin` pool key | Hint closer in time; match eventual fetch mode (Part C §6) |
| Works in browser, backend calls time out to same API | Server-side client with per-request agents; no reuse upstream | Shared keep-alive agent; verify with pool stats (§6) |
| 502s mentioning upstream prematurely closed | Origin closed connection mid-pool-cycle (max-requests or timeout) | Raise/align timeouts; enable retry-on-stale at proxy where safe |

---

## 9. Diagnostics

```text
DevTools Timing   Queueing large        → pool saturated / HTTP/1.1 cap (§8)
                  DNS/TCP/TLS = 0/blank → reused pooled connection ✓
chrome://net-internals/#sockets         → live pooled sockets per origin, idle ages
```

```bash
# curl tells you in words when reuse happens:
curl -v https://example.com/a https://example.com/b
# second request prints:  * Re-using existing connection! (#0) with client "example.com"
# (--keepalive-time N bounds how long curl itself holds the connection between transfers)

ss -tnp | grep :443        # Linux: live sockets, states (ESTABLISHED vs TIME_WAIT churn)
netstat -ano | findstr :443  # Windows equivalent
```

Server side: count connections per client in access logs / LB metrics (a healthy reused client
shows few connections, many requests each); watch `upstream_response_time` vs client TTFB gap
for the upstream-reuse question (§4); alert on `EMFILE` and on TIME_WAIT growth in the churn case.

The one-line test: **if two sequential requests to one origin both show full DNS+TCP+TLS
timings, reuse is broken somewhere — find which layer discarded the pool.**

---

## 10. Do / Don't

**Do**

- Let browsers pool: one origin, HTTP/2, and `preconnect` only what is imminent (pool entries expire).
- In server code, create **one** shared keep-alive agent/client per upstream origin; size its pool deliberately.
- Align idle timeouts so each downstream is longer than upstream; enable upstream keep-alive at proxies/LBs.
- Retry once, automatically, only on reused-connection failure before response — and only for idempotent work.
- Monitor pool saturation (Queueing phase client-side; waiting-count server-side) like any other queue.

**Don't**

- Create agents/clients per request, or set `Connection: close` / `keepAlive: false` in hot paths.
- Shard origins to "parallelise" HTTP/1.1 — multiplex instead (`WEB.07.03`).
- Blind-retry non-idempotent POSTs after a reset without an idempotency key.
- Leave response bodies unconsumed and expect their connections back.
- Assume a warmed `preconnect` lives forever; idle timeouts apply to speculation too.

---

## 11. Ownership and cross-links

| Concept | Owner |
|---|---|
| Handshake cost that reuse avoids | `WEB.01.03` |
| DNS cost also skipped on reuse | `WEB.01.02` |
| `preconnect` as pool priming | `WEB.01.07`, Part C §6 |
| Pool key = origin tuple | `WEB.01.01`, `WEB.06.01` |
| Idempotency rules for safe retry | `WEB.02.01`, `WEB.02.08` |
| Redirects forcing new origins/connections | `WEB.01.06` |
| HTTP/2 multiplexing, HTTP/3/QUIC streams | `WEB.07.03`, `WEB.07.04` |
| Queueing phase in request timing | Part D §4 (`WEB.01.04`) |
| Edge/LB placement affecting RTT of any *new* connection | `WEB.07.01` |

---

## 12. Folding back into the canonical line

> `WEB.01.05` **Keep-alive and connection reuse** [P1] · Why: reuse is the only way to make
> setup cost zero — a pooled connection skips DNS, TCP (1 RTT), and TLS (1–2 RTTs) on every
> subsequent request to that origin. Apply: HTTP/1.1 persistence is the default (keep-alive
> on, ~6 connections per origin); HTTP/2 multiplexes many streams onto one connection per
> origin so one origin suffices; align idle timeouts downstream-longer than upstream and
> enable upstream keep-alive pools at proxies; in server code share one keep-alive agent per
> upstream, never a per-request agent. Fails: connection churn from per-request agents or
> missing keep-alive upstream paying full handshakes per request; stale-socket resets when
> timeouts mismatch, retried only for idempotent work.

One addition beyond the existing line is load-bearing: **the stale-socket race and its
idempotent-only retry rule** (§5), because it is the failure operators meet first, looks like
random flakiness, and its naive fix (retry everything) creates duplicate-write bugs.

---

## Sources

- RFC 9112 — HTTP/1.1, §9.3 Connection persistence and keep-alive timeouts
- RFC 7540 / RFC 9113 — HTTP/2 multiplexing and stream management
- RFC 9000 / RFC 9114 — QUIC connections and HTTP/3 streams
- MDN, *HTTP connections* and *HTTP/2* (pooling, per-origin limits, coalescing)
- Node.js `http.Agent` and Undici Pool documentation (keepAlive, maxSockets, pool stats)

---
---

# WEB.01.06 · Redirects — expanded explanation

> Part F of the same companion file. **Non-normative.** The canonical one-liner lives in
> `01-web-platform.md`; this adds the status-code semantics, method/body rewriting rules,
> caching consequences of permanence, the hop-cost model, and the security seams.

---

## At a glance

A redirect is **not** the server sending the page. It is the server answering a complete
request/response cycle (Part D) with a 3xx status and a `Location` header that says: *discard
this, make a new request over there.* The browser then restarts the cycle at the new URL.

Five things worth carrying away:

1. **Each hop costs at least 1 RTT** — a full request/response cycle — plus DNS + TCP + TLS
   again if the target is a new origin (Part C).
2. **301 and 308 are permanent; 302, 303, and 307 are temporary.** Permanence decides whether
   browsers, CDNs, and search engines may cache the redirect itself.
3. **Method rewriting is the trap:** 301/302 historically turn POST into GET (body dropped);
   303 always converts to GET; **307/308 preserve method and body exactly.**
4. **One hop maximum** is an engineering rule, not a suggestion: collapse scheme/host/slash
   normalisation into a **single** edge redirect to the final canonical URL.
5. **`Location` from user input is an open redirect** — the generic shape of a phishing
   primitive. Allowlist targets; never echo raw input into `Location`.

---

## 1. What it is

```
Browser ── GET /old-page ──────────────► Server
Browser ◄── 301 Location: /new-page ──── Server      (no page body; cycle wasted on purpose)
Browser ── GET /new-page ──────────────► Server      (a brand-new cycle, Part D)
Browser ◄── 200 OK + page ───────────── Server
```

Three consequences follow from that shape:

- **The first cycle's only payload is an instruction.** Nothing renders from it; its cost is
  pure overhead, priced in RTTs (§6).
- **The second request is a new request**, with its own headers, cookies for the target origin,
  and — critically — possibly a **rewritten method** (§4).
- **Loops are possible by construction.** A → B → A repeats until the browser's redirect limit
  (typically ~20) aborts with `ERR_TOO_MANY_REDIRECTS`. A loop is two servers disagreeing, not
  a browser bug.

Not every 3xx is a redirect: **304 Not Modified** is a cache-validation answer with no
`Location` to follow (`WEB.02.04`), and **300 Multiple Choices** offers a list for agents to
choose from rather than auto-following. Conflating them wastes debugging time.

---

## 2. Anatomy of a redirect response

```
HTTP/2 308 Permanent Redirect
Location: https://www.example.com/new-page?x=1
Content-Length: 0

```

| Part | Meaning |
|---|---|
| **3xx status** | The instruction type: permanent/temporary (§3) and method behaviour (§4) |
| **`Location` header** | Target URL — absolute (`https://…`) or relative (`/new-page`), resolved against the request URL per Part A rules |
| **Body** | Usually empty or a short courtesy link for humans who landed by hand; browsers ignore it when following |

Fragment rule (from Part A §6, restated because redirects are where it bites): if `Location`
contains **no fragment**, the browser **inherits the fragment from the original request URL**.
`example.com/old#reviews` → `Location: /new` navigates to `/new#reviews`. The server never saw
either fragment; the browser carries it across the hop locally.

---

## 3. Status codes: permanent vs temporary

| Code | Name | Permanent? | Cacheable redirect? | Intended use |
|---|---|---|---|---|
| **301** | Moved Permanently | yes | yes (heuristic caching allowed) | Host/page permanently moved; legacy default. **Method-rewrite hazard for POST (§4)** |
| **302** | Found | no (temporary intent) | no by default | Temporary move; historically overloaded, browsers treat like 303 for POST (§4) |
| **303** | See Other | no | no by default | **After POST, redirect to a GET page** (Post/Redirect/Get): refresh-safe result pages |
| **307** | Temporary Redirect | no | no by default | Temporary move where method/body **must** survive (API migration, maintenance) |
| **308** | Permanent Redirect | yes | yes | Permanent move where method/body **must** survive — the correct modern permanent code |

Decision rules:

- **Permanent + must preserve POST (APIs, canonical host moves): 308.** It is 301's semantics
  with 307's method guarantee; choose it unless a legacy client forces 301.
- **Permanent + humans/bookmarks/SEO only: 301 or 308.** Both let caches and search engines
  consolidate on the target. Prefer 308 for consistency.
- **Temporary + preserve method: 307** (maintenance windows, canary moves).
- **Form submitted, show result page, make refresh safe: 303** — the classic Post/Redirect/Get
  pattern. The follow-up GET can be reloaded, bookmarked, and shared without resubmitting.
- **302 is the code people emit by habit and servers honour inconsistently.** If intent is
  temporary-but-preserve, emit 307; if intent is browser-navigation-after-POST, emit 303.
  Reserve 302 for compatibility cases you have actually tested.

---

## 4. Method and body rewriting — the load-bearing table

| Original request | 301 | 302 | 303 | 307 | 308 |
|---|---|---|---|---|---|
| GET / HEAD | GET / HEAD | GET / HEAD | GET (HEAD stays HEAD) | preserved | preserved |
| POST with body | **may become GET, body dropped** | **may become GET, body dropped** | **becomes GET, body dropped** | **POST + body preserved** | **POST + body preserved** |
| PUT/PATCH/DELETE | implementations vary; historically rewritten | varies | becomes GET | preserved | preserved |

Mechanics worth knowing:

- The 301/302 POST→GET rewrite is **legacy browser behaviour the HTTP specification tolerates
  for compatibility**; do not design an API that depends on the body surviving a 301/302.
  Symptom in the wild: login or checkout POST receives a redirect, browser re-requests as GET,
  order payload silently vanishes, server logs a body-less POST-then-GET pair.
- **303 is deliberate rewriting**: it exists precisely to convert a POST outcome into a
  navigable GET. Using it for API-to-API calls destroys the operation.
- **307/308 are contracts**: method, body, and (within origin rules) headers repeat. This makes
  them safe for temporary/permanent API endpoint migrations.
- Cross-origin hops add header rules: browsers and `fetch` drop `Authorization` when authority
  changes, and cookies only travel if they belong to the target origin (`WEB.06`, `WEB.03.05`).
  A redirect is not a credential-forwarding mechanism.

---

## 5. Permanence is a caching decision

The permanent/temporary bit is, operationally, a **cache permission**:

- **301/308 may be cached by browsers, CDNs, proxies, and search indexes.** Once cached, the
  origin is no longer asked — clients jump straight to `Location`. Excellent for a settled
  canonicalisation; miserable for a mistaken one: **rollback requires cache expiry/purge and
  will not reach already-cached clients quickly.** Treat emitting 301/308 like publishing,
  not like configuring.
- **302/303/307 are not heuristically cacheable** (explicit `Cache-Control`/`Expires` can
  change that). Every visit re-asks the origin, which is exactly what temporary moves want.
- Search engines mirror this: permanent codes consolidate ranking signals and eventually
  replace the old URL in indexes; temporary codes preserve the original URL's place.

Rule: if you would not be comfortable with the redirect being remembered for weeks, it is not
301/308.

---

## 6. Hop-cost model: collapsing the chain

Each hop costs **≥1 RTT** (the wasted cycle in §1). Cost grows when hops change origin, because
each new origin re-pays Part C's DNS + TCP + TLS bill:

| Chain | Hops | Extra cost beyond the final request |
|---|---|---|
| Single same-origin redirect (`/old` → `/new`) | 1 | 1 RTT |
| `http→https→www→trailing-slash` (canonical failure) | 3 | 3 RTTs **+ up to 2 extra handshakes** (scheme and host each change the origin/pool key) |
| Cross-origin redirect to final host | 1 | 1 RTT + DNS + TCP + TLS to the new origin |
| Collapsed edge rule (one 308 to final canonical) | 1 | 1 RTT, or 0 marginal on a warm CDN edge hit |

Application of the model:

- **One hop maximum** means: express scheme upgrade, host canonicalisation (`www` vs apex),
  and trailing-slash normalisation as **one rule at the edge** (CDN/LB) that jumps directly to
  the final canonical URL, preserving the query string. Three sequential framework redirects
  are the same requirement implemented three times slower and three times buggier.
- **Redirect loops** are the degenerate chain: A→B→A until the browser's ~20-redirect limit.
  Usual causes: proxy strips/forges `X-Forwarded-Proto` so the app keeps "upgrading" an
  already-https request; auth middleware redirects to `/login` while the session cookie never
  sticks (SameSite/Secure/Domain, `WEB.03.05`); slash rules in two layers toggling each other.
- **Trailing slash deserves a policy, not an accident:** pick canonical form per route class
  (directories usually slash-terminated; files/APIs usually not) and configure the framework
  once. Letting both edge and app "help" produces the toggle loop above.

---

## 7. Browser and `fetch` behaviour

- **Navigation (`<a>`, form submit, address bar):** browser follows automatically, updates the
  address bar to the final URL for permanent codes in history, adds intermediate entries
  subject to history handling. Fragment inheritance (§2) applies.
- **`fetch()` default `redirect: "follow"`:** follows up to the limit, then resolves with the
  final response; inspect `response.url` (final URL) and `response.redirected` (bool). Method
  rewriting (§4) still applies to the follow-up requests — a POST that meets a 302 arrives at
  the target as GET. `redirect: "manual"` yields an opaque response in browser contexts (status
  hidden), `redirect: "error"` rejects on any redirect — useful when a 3xx from an API is
  itself the bug.
- **curl:** does not follow unless `-L`; add `-w "%{num_redirects} %{url_effective} %{http_code}\n"`
  to count hops and see the landing URL. `-I` per hop (without `-L`) shows each `Location` in
  sequence — the fastest way to read a chain.

---

## 8. Security seams

1. **Open redirect.** `Location` built from user input (`?next=`, `?url=`, `?returnTo=`)
   reflects the attacker-chosen authority into a trusted domain's redirect: victims see
   `trusted.com` in the bar, land on `evil.com`. Defence: allowlist same-origin paths,
   parse with `new URL(input, base)` and verify `.origin` equals your own before emitting.
2. **Protocol-relative and scheme tricks.** `Location: //evil.com` inherits scheme and changes
   host; values beginning with `javascript:` or containing backslashes parse differently
   across clients (Part A §8). Validate the parsed URL, not the raw string.
3. **Header injection.** Unsanitised CR/LF in a reflected `Location` value can split the
   response. Frameworks reject this; hand-rolled responses must too.
4. **Downgrade hops.** `https → http` redirects leak any forwarded body/cookies to plaintext
   and train users to accept downgrade. Treat scheme downgrades as bugs, not compatibility.
5. **Credential forwarding.** Redirects do not forward `Authorization` across authorities, and
   target-origin cookies are the target's to set. Do not design auth flows that rely on
   redirect-carried credentials; use cookies scoped correctly instead (`WEB.03.05`).

---

## 9. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| Slow load with three quick 3xx rows in Network | Uncollapsed chain: scheme → host → slash (§6) | One edge rule → one 308/301 to final canonical |
| `ERR_TOO_MANY_REDIRECTS` | Loop: proto detection mismatch, slash toggle, or auth cookie never sticks (§6) | Fix the disagreeing layers; check `X-Forwarded-Proto` handling and cookie attributes |
| POST data gone after submit; server logs GET with no body | 301/302 method rewrite (§4) | 307/308 to preserve, or deliberate 303 → GET result page (PRG) |
| Wrong permanent target stuck for weeks | 301/308 cached by browsers/CDN/search (§5) | Emit permanent codes only when settled; purge CDN; expect client cache tail |
| `trusted.com?next=//evil.com` phish | Open redirect from unvalidated input (§8) | Allowlist same-origin paths; verify parsed origin |
| API client receives HTML login page | Auth redirect (302 to login) followed by fetch instead of a 401 contract | APIs return status codes, not navigational redirects (`WEB.02.04`) |
| Refresh works, deep link loops | Slash canonicalisation differs between edge and app (§6) | Single owner of slash policy; test hard-refresh on deep links |
| Redirect drops query parameters | Edge rule rebuilt target without query string | Preserve query in the single canonicalisation rule; verify with curl `-L` |

---

## 10. Diagnostics

```bash
# Read the chain hop by hop (no following): status + Location per hop
curl -I http://example.com/docs

# Follow, then count hops and show where you landed
curl -L -o /dev/null -s -w "hops=%{num_redirects} final=%{url_effective} code=%{http_code} time=%{time_total}\n" http://example.com/docs

# Method check on a POST that redirects: confirm whether the follow-up kept POST+body
curl -v -L -X POST -d '{"a":1}' -H 'Content-Type: application/json' https://api.example.com/old
```

DevTools: enable **Preserve log**, filter by the path, and read the row sequence — each redirect
is its own row with its own status, `Location` response header, and Timing (Part D). The
initiator column shows which row spawned the next. Note the follow-up row's method explicitly —
that is where §4 rewriting becomes visible.

---

## 11. Do / Don't

**Do**

- Collapse to **one hop at the edge**: scheme + host + slash → final canonical URL, query preserved.
- Use **308** for permanent moves that must keep method/body; **307** for temporary ones; **303** only for deliberate Post/Redirect/Get.
- Emit 301/308 only for settled canonical decisions — they will be cached beyond your rollback.
- Validate any reflected target: parse, check `.origin`, allowlist.
- APIs: return status codes (401/404/409/422), not navigational redirects, except genuine endpoint moves with 307/308.

**Don't**

- Chain framework redirects (http→https→www→slash) and call the 3 RTTs negligible.
- Rely on a POST body surviving 301/302.
- Build `Location` from unvalidated user input.
- Downgrade https→http in a redirect chain.
- Let two layers (edge and app) both own slash or scheme policy — that is the loop factory.

---

## 12. Ownership and cross-links

| Concept | Owner |
|---|---|
| Status families and specific codes | `WEB.02.03`, `WEB.02.04` |
| Relative `Location` resolution + fragment inheritance | `WEB.01.01` (Part A §5–§6) |
| Handshake cost re-paid on new origin | `WEB.01.03` (Part C) |
| Connection reuse lost across origins | `WEB.01.05` (Part E) |
| Cacheability of responses (incl. permanent redirects) | `WEB.03.02` |
| Cookie attributes behind auth-redirect loops | `WEB.03.05` |
| Open-redirect / output-encoding discipline | `SEC §2` |
| Timing phases per hop | `WEB.01.04` (Part D §4) |

---

## 13. Folding back into the canonical line

> `WEB.01.06` **Redirects** [P0] · Why: each hop is a full round trip (plus DNS+TCP+TLS again
> on a new origin) and can drop POST bodies. Apply: 301 permanent (cacheable; POST may rewrite
> to GET), 302 temporary (same rewrite hazard), 303 temporary → GET after POST (Post/Redirect/Get),
> 307 temporary + preserve method/body, 308 permanent + preserve method/body; collapse
> scheme/host/slash normalisation into one edge hop to the canonical URL, query preserved.
> Fails: http→https→www→trailing-slash chain costing 3 RTTs and up to two extra handshakes;
> POST bodies vanishing across 301/302; redirect loops aborting at the browser limit; permanent
> codes caching a wrong target; unvalidated `Location` becoming an open redirect.

One addition beyond the existing line is load-bearing: **303's deliberate POST→GET conversion
and the 307/308 preserve contract**, because the permanent/temporary axis alone does not tell
the reader which codes are safe for APIs — the method axis does.

---

## Sources

- RFC 9110 — HTTP Semantics, §15.4 Redirection 3xx (status semantics, Location, fragment inheritance)
- MDN, *HTTP redirection* and *Response.redirected* (browser/fetch behaviour, method rewriting notes)
- Fetch Standard — redirect modes and automatic following limits
- web.dev / Chrome Developers — redirect chain cost and `ERR_TOO_MANY_REDIRECTS` diagnostics

---
---

# WEB.01.07 · Resource hints — expanded explanation

> Part G of the same companion file. **Non-normative.** The canonical one-liner lives in
> `01-web-platform.md`; this adds the certainty/timing decision model, each hint's exact
> attributes and failure modes, and the modern speculation-rules layer.

---

## At a glance

A resource hint is the page **telling the browser early** about work it has not discovered yet:
an origin it will need, an asset that matters, or a route the user may visit next. Every hint
trades *certainty* against *lead time*: the less sure you are the work will be needed, the
cheaper and later the hint must be.

Five things worth carrying away:

1. **`preconnect` = DNS + TCP + TLS now** (Parts B+C). For origins the page will *definitely*
   use on the critical path.
2. **`preload` = fetch this asset at high priority now**, before the parser reaches its use.
   For the LCP asset and critical CSS/JS/fonts — one or two items, never everything.
3. **`prefetch` = fetch at idle priority for a possible future navigation.** For the next route.
4. **`dns-prefetch` = resolve the name only.** The cheap, last-resort hint for origins that
   *might* be contacted; modern browsers also infer much of this.
5. **Hints that do not match reality are worse than no hint**: wrong `as`/`crossorigin` causes
   double downloads, over-preconnecting evicts real sockets, and preloading everything delays
   the very asset it was meant to save (the canonical line's failure).

---

## 1. What it is

Browsers discover resources late: an `<img>` is found when the parser reaches it, a font when
text using it is laid out, an API origin when script finally runs. Hints move that discovery
**earlier in time and higher in certainty**, declared in `<head>`:

```html
<link rel="preconnect" href="https://api.example.com" crossorigin>
<link rel="preload" as="font" type="font/woff2" crossorigin href="/fonts/inter.woff2">
<link rel="preload" as="image" fetchpriority="high"
      imagesrcset="/hero-800.jpg 800w, /hero-1600.jpg 1600w" imagesizes="100vw" href="/hero-1600.jpg">
<link rel="prefetch" href="/next-route">
<link rel="dns-prefetch" href="https://analytics.example.com">
```

The same hints can also arrive as HTTP `Link:` response headers (edge/CDN), and in the extreme
case as **103 Early Hints** before the HTML itself arrives (`WEB.07.05`) — the earliest a hint
can possibly be acted on.

A hint is a **scheduling instruction, not a loading guarantee**. Browsers apply their own
limits, priorities, data-saver rules, and network conditions; a hint the browser judges wasteful
may be deferred or dropped. Design hints so that ignoring one is never fatal.

---

## 2. The decision model: certainty × lead time

Choose the hint by answering two questions: *Will this definitely be needed?* and *How soon?*

| Certainty / timing | Hint | Work started | Typical priority |
|---|---|---|---|
| Origin, definitely + soon (critical API/fonts) | `preconnect` | DNS + TCP + TLS | medium (connection setup) |
| Asset, definitely + soon (LCP image, critical CSS/font) | `preload` | full fetch into cache | **highest** |
| Asset, definitely + later on this page (below-fold hero video poster, module graph) | `fetchpriority="high"` on the element itself, or `modulepreload` | fetch, reprioritised | high |
| Route/resource, probably + next navigation | `prefetch` | idle/low-priority fetch into cache | lowest |
| Origin, maybe + later (maybe-used third party) | `dns-prefetch` | DNS only | lowest |
| Whole next page, probable + on intent (hover) | Speculation Rules `prerender` (§6) | full document prerender | speculative |

Reading the table as a ladder is the practical skill: **each row down costs less and commits
less.** The canonical line's ordering — "preconnect for critical origins, preload for LCP asset,
prefetch for next route, dns-prefetch last" — is this ladder in prose.

---

## 3. `preconnect` — pay the handshake early

Does DNS resolution + TCP + TLS for an origin during parsing, then pools the socket for reuse
(Parts B, C, E). Saves the serial DNS→TCP→TLS bill (§Part C cost table) at the moment of first
real use.

Rules that decide whether it works:

- **Match the pool key.** `crossorigin` must match how the eventual fetch will be made:
  font fetches are always CORS-mode, so a font origin needs `<link rel="preconnect" crossorigin>`;
  credentialed API fetches need the credentialed mode. A mismatched preconnect warms a pool entry
  the real request cannot use — silently wasted (Part E §2).
- **Hint the final origin.** If the origin redirects, preconnecting the pre-redirect host warms
  the wrong pool (Part F).
- **Few and early.** Browsers cap concurrent preconnects (order of ~6). Beyond the cap, hints
  evict each other and the earliest in `<head>` tend to win. One to three critical origins is
  the realistic budget; "preconnect everything" preconnects nothing reliably.
- **Expiry applies.** Idle pooled sockets die by timeout (Part E §4). A preconnect in `<head>`
  for an origin first used 30 s later may already be cold.

---

## 4. `preload` — fetch now, at high priority

Instructs the browser to download an asset immediately at high priority and hold it in the
memory/HTTP cache until the real reference arrives, avoiding the late-discovery delay for
critically-needed resources: hero/LCP image, critical CSS, the one webfont that renders
above-the-fold text, a mandatory JS bundle.

Attributes are part of the contract, and wrong attributes have concrete costs:

| Attribute | Why it must be right |
|---|---|
| `as` (required) | Tells the browser the asset *kind* (`font`, `image`, `script`, `style`, `fetch`, …). Wrong `as` → the later real fetch is treated as a different resource → **double download** and a console warning |
| `type` | MIME hint (`font/woff2`, `image/jpeg`); mismatches can void the preload |
| `crossorigin` | Fonts are always fetched in CORS mode: a font preload without it downloads **twice** (once anonymous-mismatched, once real) |
| `imagesrcset` + `imagesizes` | Responsive LCP image: preload must select the **same candidate** the `<img>` will. Mismatch downloads the wrong size *and* the right one |
| `media` | Conditional preload (only download under matching media query); omit it and the asset downloads unconditionally |
| `fetchpriority` | Override: `high` for LCP, `low` to teach the browser this preload is *not* critical |

The canonical failure — *preloading everything competes with the critical path* — works like
this: preloads enter at high priority and contend for the same bandwidth and connection slots
as the true LCP asset. Ten preloaded fonts/images before the hero image delay the hero image.
Preload is a **budget of one or two**, spent on whatever DevTools/Lighthouse identifies as the
late-discovered critical asset (Part D timing), and removed the moment measurement disagrees.

Related but distinct: `rel="modulepreload"` preloads an ES module **and its static dependency
graph** for `<script type="module">` pages, removing the waterfall of import discovery. Same
high-priority family, narrower job.

---

## 5. `prefetch` and `dns-prefetch` — cheap speculation

**`prefetch`** (`rel="prefetch"`) fetches a resource at the lowest priority during idle time,
storing it for a *future* navigation — the classic case is the next likely route in an SPA, or
the next article in a series. Variants: prefetching a module graph for a lazy route chunk, or
hover-triggered prefetch (`mouseenter` → `link.rel = 'prefetch'` appended dynamically) raises
certainty with user intent before spending bandwidth.

Behaviour to expect:

- Browsers schedule prefetch **after** load-critical work and may suppress it under Save-Data,
  slow networks, or low battery. Suppression is correct behaviour, not a bug.
- Prefetched responses live in the HTTP cache under normal cache rules (`WEB.03.02`); a
  prefetched page whose response carried `no-store` cannot be reused — check headers before
  blaming the hint.
- Over-prefetching wastes the user's data budget invisibly. Prefetch the predicted route, not
  the sitemap.

**`dns-prefetch`** resolves only the hostname (Part B Step 4–7, no connection). It is the
cheapest possible hedge for third-party origins that *might* be contacted later (analytics,
widgets), and the appropriate fallback where `preconnect` is unjustified. Modern browsers land
many lookups speculatively anyway, which is why dns-prefetch is correctly described as *last*:
reach for it when you have many maybe-origins and no certainty budget.

When both `dns-prefetch` and `preconnect` name an origin, preconnect subsumes the lookup; emit
one, not both.

---

## 6. Speculation Rules: prefetch grown up (prerender)

The modern layer above prefetch is the **Speculation Rules API**: a JSON block declaring
speculative loads of whole documents.

```html
<script type="speculationrules">
{
  "prerender": [
    { "source": "document", "urls": ["/pricing"], "eagerness": "moderate" }
  ],
  "prefetch": [
    { "source": "list", "urls": ["/docs/getting-started"], "eagerness": "conservative" }
  ]
}
</script>
```

| `eagerness` | Trigger | Use |
|---|---|---|
| `immediate` | as soon as rules parse | only for near-certain next pages |
| `eager` | shortly after load | predicted primary navigation |
| `moderate` | after a hover/touch-down delay | nav links — the balanced default |
| `conservative` | only on explicit intent signals | expensive payloads, low certainty |

Semantics that matter:

- **Prerender** builds the full next page invisibly (DOM, CSS, JS executed, network fetched) so
  activation on click feels instant. It costs real CPU, memory, and bandwidth *before* the user
  commits — hence intent-gated eagerness.
- **Side effects run.** Scripts, analytics beacons, and any non-idempotent inits execute during
  prerender. Pages must tolerate being prerendered (no one-time beacons, no auto-playing media
  assumptions); analytics need activation-aware logging or counts double.
- **Cross-origin prerender requires explicit opt-in** from the target (`Supports-Loading-Mode`
  permission policy etc.); same-origin is the dependable default.
- The legacy `<link rel="prerender">` was removed from Chrome; the rules API is its replacement.
  Older `rel=prefetch` for documents remains the widely-supported floor.
- Speculative requests carry purpose headers (`Sec-Purpose: prefetch/prerender`); servers and
  logs can (and should) treat them distinctly rather than as user traffic.

Prerender is the highest-commitment hint in this entry: it converts *possible future navigation*
into *paid present work*. Its failure mode is never correctness of the eventual page — it is
resource waste and double side-effects when prediction misses.

---

## 7. Priority hints on the elements themselves

Hints are not only `<link>` lines. The `fetchpriority` attribute (`high`/`low`/`auto`) on
`<img>`, `<script>`, and `<link>` lets the page reprioritise resources the browser would
otherwise discover in parser order:

- LCP `<img fetchpriority="high">` — the above-the-fold hero starts maximally early.
- Below-fold images and deferrable scripts `fetchpriority="low"` — stop them competing with
  the hero and critical CSS.

This is the per-element twin of `preload`: preload *moves discovery earlier*; fetchpriority
*reorders what was already discovered*. Measure first (Lighthouse flags "Largest Contentful
Paint image was not lazily loaded / was deprioritised"), then annotate the two or three elements
that matter.

---

## 8. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| LCP got *slower* after adding preloads | Preloaded everything; high-priority preloads competed with the true LCP asset (§4) | Preload only the measured LCP asset (1–2 max); `fetchpriority="low"` on the rest |
| Console: "preload not used within a few seconds" / double download | Wrong `as`, missing `crossorigin` (fonts), or `imagesrcset` mismatch (§4) | Match attributes to the real fetch exactly; check DevTools for duplicate requests |
| Preconnect does nothing | `crossorigin` pool-key mismatch, redirect target hinted instead of final, or socket expired (§3) | Match eventual fetch mode; hint final origin; hint close to use |
| Dozens of preconnects, none warm when needed | Cap (~6) eviction among speculative sockets (§3) | Budget 1–3 critical origins; drop the rest to `dns-prefetch` |
| Prefetch never happens on real devices | Save-Data/slow network suppression (§5) — by design | Accept it; measure with data-saver off before "fixing"; keep predictions narrow |
| Analytics double-count / page side-effects fire | Prerender executed scripts before activation (§6) | Intent-gated `eagerness`; activation-aware analytics; no beacons on prerender |
| Hints ignored entirely | Placed late in body, after the assets they describe; or duplicated/conflicting hints | `<head>` only, early; one hint per origin/asset |
| Site slower on metered mobile after hints added | Prefetch/prerender spending the data budget on guesses (§§5–6) | Raise certainty bar: hover intent, next-route only, respect Save-Data signals |

---

## 9. Diagnostics

```text
DevTools Network "Priority" column
   Highest/High  → preload / fetchpriority=high asset
   Lowest        → prefetch / dns-prefetch work
   Initiator tab → "preload scanner" or "parser" tells you *why* it started when it did

Warnings to treat as bugs until proven otherwise:
   "The resource ... was preloaded using link preload but not used within a few seconds"
   duplicate request for the same URL (attribute mismatch, §4)
```

```bash
# What the edge actually sends (Link headers / 103 Early Hints show up here)
curl -I https://example.com
# Look for: link: </hero.jpg>; rel=preload; as=image   (and 103 blocks with -v)
```

Lighthouse audits that map to this entry: *Preconnect to required origins*, *Preload key
requests*, *Properly size images* (the imagesrcset-match partner), and LCP-element diagnostics.
`chrome://net-internals/#sockets` shows the pooled results of preconnects, including expiries.

Verification habit: add hints **one at a time behind measurement**. A hint is a hypothesis
("this asset is discovered too late"); the Network priority/timing columns are the experiment.

---

## 10. Do / Don't

**Do**

- Spend hints by certainty: `preconnect` critical origins, `preload` the measured LCP asset, `prefetch` the predicted next route, `dns-prefetch` the maybe-origins.
- Getting attributes exactly right: `as`, `type`, `crossorigin` for fonts, `imagesrcset`/`imagesizes` for responsive hero images.
- Place hints early in `<head>` (or `Link:` headers / Early Hints at the edge).
- Use hover/intent signals before spending on prefetch/prerender.
- Re-measure after each hint; remove hints that measurement does not support.

**Don't**

- Preload everything — you have built a priority inversion that delays your own LCP asset.
- Preconnect a crowd of origins; the cap evicts the ones you cared about.
- Warm the wrong pool: mismatched `crossorigin` or pre-redirect origins.
- Treat suppressed prefetch on Save-Data as a bug; it is the feature working.
- Prerender pages whose scripts assume they are the visible page.

---

## 11. Ownership and cross-links

| Concept | Owner |
|---|---|
| DNS lookup that `dns-prefetch`/`preconnect` accelerate | `WEB.01.02` |
| TCP+TLS cost that `preconnect` pays early | `WEB.01.03` |
| Connection pool that preconnect primes (and expiry) | `WEB.01.05` |
| Redirect targets: hint the final origin | `WEB.01.06` |
| TTFB/LCP budgets hints are spent against | `WEB.01.08` |
| 103 Early Hints as header-delivered preloads | `WEB.07.05` |
| Critical-path loading strategy, fonts and images | `PERF §2`, `PERF §4` |
| Route-level prefetch in frameworks/routers | `FW §7`, `DATA §5` |

---

## 12. Folding back into the canonical line

> `WEB.01.07` **Resource hints** [P1] · Why: hints let the browser start work early — before
> the parser discovers the need — trading certainty against lead time. Apply: `preconnect`
> (DNS+TCP+TLS) for the one to three critical origins, with `crossorigin` matching the eventual
> fetch; `preload` (with exact `as`/`type`/`crossorigin`, and `imagesrcset` for the responsive
> LCP image) for the measured LCP asset or critical font — one or two, never everything;
> `prefetch` at idle priority for the predicted next route; `dns-prefetch` last, for maybe-used
> third parties; Speculation Rules prerender only behind intent signals. Fails: preloading
> everything competing with the critical path; attribute mismatches causing double downloads;
> preconnect crowds evicting each other under the ~6-socket cap.

One addition beyond the existing line is load-bearing: **the certainty ladder made explicit**
(DNS-only → full connect → asset fetch → whole-page prerender, each gated by how sure you
are), because the original ordering lists the hints but not the decision rule that chooses
between them under uncertainty.

---

## Sources

- MDN, *`<link rel="preconnect">`*, *`preload`*, *`prefetch`*, *Speculation Rules API* (attributes, priorities, eagerness)
- RFC 8297 — HTTP Early Hints (103) as header-delivered preloads
- W3C Resource Hints — `dns-prefetch` / `preconnect` semantics and processing model
- web.dev, *Preload critical assets* and *Speculation Rules* (Chrome implementation notes, activation caveats)

---
---

# WEB.01.08 · TTFB — expanded explanation

> Part H of the same companion file, completing §1. **Non-normative.** The canonical one-liner
> lives in `01-web-platform.md`; this adds the exact definitions (there are two), the phase
> budget, measurement discipline, and the server/edge fixes the number points at.

---

## At a glance

**TTFB (time to first byte)** is the time from starting a request until the **first byte of the
response** arrives. Until that byte lands, the browser cannot parse one element, discover one
asset, or paint one pixel — every later stage of Parts D and the rendering pipeline waits behind
it. That is the whole meaning of the canonical line: *it gates every byte after it.*

Five things worth carrying away:

1. **There are two TTFBs** and confusing them misassigns blame: *total* TTFB (navigation start →
   first byte, includes DNS/connect/TLS) vs *server waiting time* (request sent → first byte,
   DevTools' "Waiting for server response").
2. **Measure server and edge separately.** A CDN hit and an origin hit are different systems
   with different budgets, and only an edge hit removes the origin from the number.
3. **Cache HTML at the edge** for cacheable surfaces; stream the shell so first byte carries
   head + critical CSS while data-dependent regions finish.
4. **Server think time is usually a waterfall**: auth/session lookups, serial data fetches,
   cross-region database round trips. Parallelise, colocate, cache — in that order of leverage.
5. **Judge TTFB in the field at p75** (Chrome thresholds: ≤ ~800 ms good, > ~1.8 s poor), not
   from one warm localhost curl. And distrust a fast TTFB that serves an empty shell — meaningful
   paint is the real gate.

---

## 1. What it is: two numbers, one name

```
Navigation starts
   │ queueing · DNS (WEB.01.02) · TCP (WEB.01.03) · TLS · request sent
   │                                              │
   │◄──────── total TTFB (responseStart) ────────►│ first response byte
   │                                              │
   │            ◄── server waiting time ──►        │
   │              (DevTools "Waiting")             │
```

| Number | Measured from → to | Includes | Typical tool |
|---|---|---|---|
| **Total TTFB** | navigation/request start → first byte | queueing, DNS, TCP, TLS, upload, server think | Navigation Timing `responseStart`; curl `time_starttransfer` |
| **Server waiting time** | request fully sent → first byte | server/edge processing only | DevTools Timing "Waiting for server response"; curl `time_starttransfer − time_appconnect` for https |

Why the distinction is load-bearing: a page can have excellent server waiting time (30 ms) and
terrible total TTFB (900 ms) purely from distance, DNS, and handshake costs — and the fix belongs
to delivery (edge proximity, reuse, preconnect), not application code. Conversely a nearby edge
cache miss can make total and waiting nearly equal, pointing at the origin. **Report both
numbers, or you will send the wrong team to fix the wrong phase** (the phase→owner table in
Part D §4 is this same argument).

A note on "first byte": with streaming responses, first byte is the first flushed chunk — often
response headers plus document head. That is precisely the quantity streaming optimises (§4),
and precisely why a fast TTFB with an empty shell can be a vanity metric (§7).

---

## 2. What TTFB is made of (the budget)

Decompose before optimising. Each line is a different fix owned by a different layer:

| Component | Typical size | Fix layer |
|---|---|---|
| Queueing (no free connection) | 0 unless saturated | Origin count, HTTP/2 (Parts C/E) |
| DNS lookup | 0 cached → 100 ms+ cold | Caching, preconnect (Parts B/G) |
| TCP + TLS handshake | 1–3 RTTs (Part C table) | Reuse, TLS 1.3, edge proximity |
| Request upload | ~0 for GET; real for large POSTs | Payload size |
| **Edge/CDN lookup** | ~1–10 ms on HIT | Cacheability, cache keys (`WEB.03.08`) |
| **Origin routing** (LB, TLS termination, WAF) | 1–30 ms | Edge config, colocated termination |
| **App code before first byte** | 10 ms → seconds | §5 |
| **Database / upstream calls** | RTT × number of serial queries | §5 |
| **SSR render before flush** | full template cost | Streaming (§4) |
| Network transit of first byte | distance floor (~RTT/1) | Edge placement (`WEB.07.01`) |

Two readings:

- **Distance is a floor under everything.** A user on another continent pays tens of ms of pure
  transit before any server code runs. Edge caching/termination near the user is the only fix
  that lowers the floor itself.
- **Serial round trips multiply.** Twenty sequential database queries at 50 ms cross-region
  RTT is 1 s of server waiting time from *distance inside your own architecture*. Colocating
  app and database in one region converts that line into ~1 ms queries.

---

## 3. How to measure it correctly

**In the browser (per request):**

- DevTools → Network → request → **Timing**: read *Waiting for server response* for server
  waiting time; the phases before it give total TTFB by subtraction from the waterfall start.
- Navigation Timing API for the page itself:

```javascript
const [n] = performance.getEntriesByType("navigation");
console.table({
  dns:      n.domainLookupEnd - n.domainLookupStart,
  tcpTls:   n.connectEnd - n.connectStart,          // includes TLS when secureConnectionStart present
  waiting:  n.responseStart - n.requestStart,       // server waiting time
  totalTtfb: n.responseStart - n.fetchStart,        // total, incl. connect phases
});
```

**From the shell (per phase, no browser):**

```powershell
curl.exe -o NUL -s -w "dns=%{time_namelookup} tcp=%{time_connect} tls=%{time_appconnect} ttfb=%{time_starttransfer}`n" https://example.com
# server waiting ≈ ttfb − tls (https) ; total TTFB = ttfb
```

**From the server (the breakdown inside Waiting):** the `Server-Timing` response header lets
the origin annotate its own phases for the browser and for tooling:

```
Server-Timing: cache;desc="HIT", db;dur=42, app;dur=87
```

Cross-origin JavaScript reads it only with `Timing-Allow-Origin`; first-party pages and DevTools
surface it regardless. Pair it with CDN status headers (`cf-cache-status`, `x-cache`, `age`)
to prove HIT vs MISS per request.

**Field vs lab discipline:**

- Chrome's Core Web Vitals thresholds for TTFB are field (CrUX, real users) **p75** values:
  good ≤ ~800 ms, poor > ~1.8 s. A single warm-cache localhost measurement is evidence about
  almost nothing; report location, cache state, and percentile, or say nothing.
- Always record: edge HIT or MISS, cold or warm (serverless cold starts, §6), distance/region,
  and redirect count (Part F hops are inside total TTFB and are often the whole story).

---

## 4. Fix 1: cache HTML at the edge, stream the shell

**Edge caching** removes the origin from the number entirely on a HIT: the edge answers from
nearby storage in single-digit ms. Levers, in order:

1. **Make the HTML cacheable in the first place.** Public/anonymous document responses with
   sane `Cache-Control` (`WEB.03.02`), cache keys stripped of tracking params and normalised
   (`WEB.03.08`). The common silent killer is a technically-personalised response: a session
   cookie set on an otherwise public page, or `Vary: Cookie`, fragments or forbids the edge
   cache — often by accident (analytics consent writes, A/B buckets).
2. **Cache the shell, personalise at the edge or client.** Serve a cached public shell HTML
   (header/nav/footer, critical CSS inlined or preloaded per Part G) and inject user-specific
   fragments via edge functions reading a session/KV store, or client-side fetch after first
   paint. The user's name does not need to be in the first byte.
3. **Stale-while-revalidate for tolerable staleness.** Serve stale instantly, revalidate in
   background (`WEB.03.02`): TTFB stays at edge speed while freshness catches up one request
   behind.
4. **Stream when personalisation or data must be server-side.** SSR with streaming (Suspense
   boundaries / deferred holes): flush `<head>`, critical CSS, and shell immediately; stream
   data-dependent regions as they resolve. First byte now carries paintable content, and the
   slowest data source no longer gates the fastest parts. Costs to accept: completion of the
   document (and analytics beacons) happens later; data waterfalls *inside* the server must
   still be parallelised (§5).

What edge caching does **not** fix: authenticated/API responses (correctly private), and
empty-shell vanity — an SPA shell served from cache in 20 ms whose meaningful content waits on
JS bundle + API waterfall has moved the wait, not removed it. Judge by FCP/LCP (`PERF §1`), keep
TTFB as the diagnostic, not the goal.

---

## 5. Fix 2: shrink server think time before first byte

When the origin must think, the inside of *Waiting* is usually this list, in leverage order:

1. **Serial data waterfalls.** Session → user → permissions → page data → related modules,
   each awaiting the last. Parallelise independent fetches (data-loader level `Promise.all` /
   framework loaders); start every fetch that does not depend on another *before* awaiting any.
2. **Auth/session work on the critical path.** A synchronous session-store lookup (often a
   cross-region DB/Redis round trip) before rendering. Defer non-critical identity work past
   first byte; cache session resolution at the edge; never block public pages on login state.
3. **Cross-region service calls.** App in region A, database in B, payments API in C: each hop
   is a Part C handshake cost reused, but the *RTT* is paid per query. Colocate app+primary
   store; put a replica/cache near the app; batch queries (the classic N+1 is a TTFB bug
   wearing a database costume).
4. **Full render before flush.** Template rendering the entire page before sending byte one.
   Streaming (§4) plus partial caching (cache static fragments, render only dynamic holes).
5. **Blocking middleware.** Geo/locale redirects (Part F chains!), consent/AB bucket writes,
   bot checks that call out synchronously. Each is small; stacked pre-render they are the
   budget. Move what can move after first byte; collapse what cannot into one edge rule.
6. **Connection re-acquisition per request.** App→DB and app→upstream pools too small or
   keep-alive disabled (Part E §6 applied inward): the origin pays handshake RTTs *inside*
   its own Waiting phase. Shared pools, sane timeouts.

Serverless/edge-function note: cold starts (container spin-up, runtime init, dependency load)
land entirely inside Waiting and only appear at p95/p99. Mitigations are platform-level
(always-on minimum instances, provisioned concurrency, edge runtimes with fast startup) —
measure the tail, not the mean, and expect the first request after idle to be the honest sample.

---

## 6. Fix 3: spend the pre-wait phases well (they are inside total TTFB)

Total TTFB includes Parts B/C/G territory, and often dominates on mobile or distant users:

- **Reuse + preconnect** (Parts E/G): warm pool entry = DNS/TCP/TLS phases collapse to ~0.
- **Edge termination near users** (`WEB.07.01`): cuts transit floor and handshake RTTs together.
- **TLS 1.3 + resumption** (Part C): 1 RTT instead of 2, 0-RTT for safe early data.
- **One redirect maximum** (Part F): every hop's cycle is inside total TTFB before the real
  request even starts.
- **103 Early Hints** (`WEB.07.05`): do not reduce TTFB, but overlap asset discovery with the
  wait — the browser preloads critical assets *while* the origin thinks. The correct mental
  model: Early Hints hide asset latency behind TTFB; streaming and caching reduce TTFB itself.

---

## 7. Failure catalogue

| Symptom | Root cause | Fix |
|---|---|---|
| 800 ms+ TTFB; client optimisations invisible in LCP | Waiting phase dominates; everything downstream queues behind first byte (canonical failure) | §4/§5: edge-cache or stream; parallelise server fetches; measure phase split first |
| Fast Waiting, slow total TTFB | DNS/connect/TLS/distance phases (§2) — delivery problem misfiled as app problem | Edge proximity, reuse/preconnect, TLS 1.3 (Parts B/C/E/G) |
| Edge "never hits" despite cacheable page | Cache-key fragmentation (`?utm_*`, param order) or accidental personalisation (`Vary: Cookie`, session cookie on public page) | Normalise keys; make shell anonymous, personalise downstream (`WEB.03.08`) |
| p50 fine, p95 terrible | Cold starts, cache expiry stampedes, one slow upstream dependency | Warm capacity; stale-while-revalidate; timeouts+fallback per dependency |
| TTFB excellent, LCP still slow | Empty-shell vanity: fast cached shell, meaningful content behind JS/API waterfall | Judge by FCP/LCP; stream real content in shell; preload LCP asset (Part G) |
| One slow query class (e.g. search pages) | N+1 or unindexed query inside render path | Batch/cache the query; add index; colocate DB (§5) |
| TTFB regressed after deploy, code diff innocent | New blocking middleware (auth/session/geo) added pre-render, or redirect rule duplicated at edge+app | Audit pre-first-byte work in the diff; single-owner redirect policy (Part F) |
| "Fixed" by one warm curl test | Cold/warm, HIT/MISS, and location uncontrolled (§3) | Measure matrix: cold/warm × HIT/MISS × regions; report p75 field data |

---

## 8. Do / Don't

**Do**

- Report **both** numbers (total TTFB and server waiting) with HIT/MISS and region attached.
- Cache the public shell at the edge; personalise after first byte (edge fragment or client).
- Stream SSR so first byte carries head + critical CSS + shell; parallelise the data behind holes.
- Colocate app and primary store; pool connections inward as well as outward.
- Watch p75/p95 in the field (CrUX/RUM); treat lab numbers as hypotheses.

**Don't**

- Optimise client rendering while Waiting is 800 ms — invisible by construction.
- Let a dashboard's "TTL session for everyone" (`Vary: Cookie` on public HTML) silently disable edge caching.
- Serialise independent server fetches; a waterfall inside Waiting is still a waterfall.
- Celebrate a fast empty-shell TTFB while LCP waits on a client-side waterfall.
- Extrapolate mobile/distant-user experience from a warm localhost curl.

---

## 9. Ownership and cross-links

| Concept | Owner |
|---|---|
| Timing phases incl. Waiting | `WEB.01.04` (Part D §4) |
| DNS phase inside total TTFB | `WEB.01.02` |
| TCP/TLS phases inside total TTFB | `WEB.01.03` |
| Reuse / queueing before request sent | `WEB.01.05` |
| Redirect hops inside total TTFB | `WEB.01.06` |
| Preconnect/preload overlapping the wait | `WEB.01.07` |
| Cache directives and CDN cache keys | `WEB.03.02`, `WEB.03.08` |
| Edge caching, compression, HTTP/2–3 delivery | `WEB.07.01`–`WEB.07.04` |
| 103 Early Hints during the wait | `WEB.07.05` |
| CWV thresholds and field measurement | `PERF §1` |
| SSR/streaming rendering models | `FW §1`, `FW §10` |

---

## 10. Folding back into the canonical line

> `WEB.01.08` **TTFB** [P1] · Why: it gates every byte after it — no HTML parse, asset
> discovery, or paint begins until the first response byte arrives. Apply: measure **both**
> server waiting time (request sent → first byte) and total TTFB (start → first byte) at the
> server *and* the edge, in the field at p75 (≤ ~800 ms good); cache HTML/shell at the edge
> with normalised keys and stale-while-revalidate; stream the shell so first byte carries
> critical CSS while data holes resolve; parallelise pre-render fetches and colocate app+DB
> to cut serial RTTs inside Waiting. Fails: 800 ms TTFB making any client optimisation
> invisible; accidental personalisation (`Vary: Cookie`) silently disabling edge cache;
> fast empty-shell TTFB masking slow LCP; judging by one warm curl instead of cold/HIT/MISS
> field percentiles.

One addition beyond the existing line is load-bearing: **the total-vs-waiting distinction**
(§1), because "measure server + edge" without it sends delivery problems to application
engineers and application problems to the CDN, and neither team can fix the other's phase.

---

## Sources

- MDN, *PerformanceNavigationTiming* and *Server-Timing* (responseStart semantics, header annotation)
- web.dev, *Time to First Byte* and Core Web Vitals thresholds (field p75: ~800 ms good / ~1.8 s poor)
- RFC 9110 — HTTP semantics (response generation, caching interplay)
- RFC 8297 — HTTP Early Hints (overlapping asset discovery with server wait)
