# HTML §6 — SEO, social metadata, structured data — detailed reference

**Scope.** Deep reference for the seven concepts in §6 of `02-html-semantics.md`:

- `HTML.06.01` Title and description `[P1]`
- `HTML.06.02` Canonical URL `[P1]`
- `HTML.06.03` robots meta `[P2]`
- `HTML.06.04` Open Graph and Twitter cards `[P1]`
- `HTML.06.05` Structured data `[P2]`
- `HTML.06.06` Crawlability `[P2 — arguably P1]`
- `HTML.06.07` Semantic URL structure `[P2]`

**Source.** §6, lines 1095–1103, in the shared `reference/02-html-semantics.md` copies.

**Copy note.** The Desktop copy is clean. The Pictures copy line 1103 contains a backslash escape artifact in the example `/p?id=88213&ref=x`; the repeated backslashes are not part of the intended URL.

**Status.** Study/reference file. Platform-specific limits, rich-result eligibility, social-card specifications, and crawler behavior change over time; verify those details against current official documentation before relying on them.

**Last updated.** 2026-12-17.

---

## How to use this reference

Each concept follows the same structure:

1. **Precise definition** — standards-grounded wording.
2. **Plain-language model** — the mental model.
3. **How it works** — the actual mechanism.
4. **When and where** — scope and placement.
5. **Failure modes** — what breaks and why.
6. **Example** — a minimal usable pattern.
7. **Verification** — how to check it.
8. **Related** — cross-links to other concepts.
9. **Volatility** — what is durable and what may age.

Use the **precision baseline** first, then the concept sections, then the **cross-concept failure matrix** and **analysis checklist** at the end.

---

## At a glance

| ID | Priority | Core job | Main failure | Volatility |
|---|---|---|---|---|
| `HTML.06.01` | P1 | Unique title and description for identification, accessibility, relevance, and CTR | Generic/duplicate titles; descriptions ignored or rewritten | Medium — limits and SERP rewriting are heuristics |
| `HTML.06.02` | P1 | Declare the preferred URL among duplicates and variants | Canonical points to an invalid/noindex URL, or is treated as a directive | Low–medium — hint behavior can change |
| `HTML.06.03` | P2 | Per-page indexing and snippet/preview control | `noindex` blocked from crawling; used as security | Medium — directive support and policies vary |
| `HTML.06.04` | P1 | Control social/chat link previews | Blank, gray, broken, or generic preview | High — platform specs and caches change |
| `HTML.06.05` | P2 | Machine-readable entity and relationship data | Invalid or mismatched markup; expecting guaranteed rich results | High — rich-result types and policies change |
| `HTML.06.06` | P2 — arguably P1 | Make content discoverable, fetchable, renderable, and indexable | Client-only shell; JS-only links; robots blocking rendering | Medium — crawler rendering improves, principle is durable |
| `HTML.06.07` | P2 | Readable, stable, shareable, normalized URLs | Opaque/tracking URLs; slug changes without 301s | Low–medium — SEO weight changes, stability remains |

---

## Precision baseline

| Original claim | Precise correction |
|---|---|
| Title ≤60 characters; description 140–160 characters | These are writing heuristics. Search-result truncation is pixel-, device-, font-, and language-dependent. Meta description is not a ranking factor. |
| Canonical “prevents duplicate-content dilution” | Canonical is a hint that helps consolidate signals. It is not a redirect or guarantee. The target must be 200, crawlable, and indexable. |
| `noindex` on private and thin pages | `noindex` works only if the page is crawlable. It is not security. Do not block the page in `robots.txt` while relying on `noindex`. |
| Open Graph needs title, description, image, and `twitter:card` | Also include `og:url`, `og:type`, an absolute public image URL, and alt text. Server-render the tags; explicit Twitter tags are safer than fallback. |
| Structured data produces rich results | Rich results are eligibility, not a guarantee. FAQ rich results are restricted; HowTo rich results are deprecated. Markup must match visible content. |
| Crawlability is P2 | It is foundational — arguably P1. `robots.txt` controls crawling, not indexing. Sitemaps are hints, not guarantees. |
| Semantic URLs: no IDs, no query strings, no slash inconsistency | Query strings are legitimate for search, filters, sorting, and pagination. IDs can be stable. Slug changes require 301s. |

---

# `HTML.06.01` — Title and description `[P1]`

## Precise definition

`<title>` is the HTML metadata element that represents the document’s title or name. A normal HTML document has one `<title>` in `<head>`; its text content is exposed to browsers, accessibility APIs, and search engines.

`<meta name="description" content="...">` is named metadata that supplies a summary of the page. It is not a ranking factor, and search engines are not required to use it as the search snippet.

Neither element is the visible `<h1>`, and the global `title="..."` attribute is a different feature used for tooltips/accessible hints on individual elements.

## Plain-language model

The title is the page’s **name tag**. The description is its **short pitch**.

The name tag is used everywhere the page appears out of context: the browser tab, bookmark, history entry, window title, screen-reader announcement, and search-result link. The pitch is a candidate snippet in search results.

## How it works

- **Browser:** uses `<title>` for the tab label, window title, default bookmark name, and history entry.
- **Accessibility:** screen readers announce the document title; WCAG 2.4.2 Page Titled requires pages to have titles that describe their topic or purpose.
- **Search:** the title is a relevance and link-text input. Search engines may rewrite the title link when it is empty, generic, spammy, or mismatched with the page.
- **Description:** a candidate snippet. Search engines may use it, rewrite it, or generate a snippet from page content based on the query.
- **SPA:** `document.title` must be updated on every route change so tabs, bookmarks, and assistive technology stay accurate.

## When and where

- Every document needs a useful title, including `noindex` and internal pages.
- Every page intended to appear in search results should have a unique, specific description.
- Put both in `<head>`, server-rendered in the initial HTML.
- Use per-page values: product name, article headline, category, pagination (“Page 2”), localized variants.
- In an SPA, update the title and description on every route change.

## Failure modes

- **Missing or empty title:** browser shows the URL or filename; bookmarks are ambiguous; screen-reader users lose page context.
- **Duplicate or generic title:** “Home”, “Shop”, or “Untitled” makes pages indistinguishable and can split relevance.
- **Title too long:** search results truncate by pixel width, not character count; mobile, fonts, and language change the cutoff.
- **Keyword stuffing or clickbait:** search engines may rewrite the title; users may distrust it.
- **Missing description:** search engines generate a snippet from body text, often pulling an awkward sentence or missing the value proposition.
- **Duplicate or irrelevant description:** low CTR; mismatch between promise and page.
- **Implementation defects:** multiple `<title>` or description tags; unescaped quotes in `content`; stale SPA metadata; templates that repeat one global value.

## Example

```html
<title>Invoice automation for freelancers | Acme</title>
<meta name="description"
      content="Create, send, and track invoices in minutes. Free for your first three clients.">
```

Weak examples:

```html
<title>Home</title>
<meta name="description" content="Welcome to our website.">
```

## Verification

- View source and rendered DOM: one non-empty title; one relevant description.
- Check the browser tab, bookmark, history, and screen-reader page title.
- Preview the search result at desktop and mobile widths.
- Check Search Console Performance for CTR and impressions; allow time for changes.
- Crawl sitemap URLs and check titles/descriptions for duplicates.
- For SPAs, navigate every route and confirm the metadata changes.
- Confirm HTML escaping: quotes and ampersands render correctly.

## Related

`<h1>` (visible heading), Open Graph `og:title`/`og:description` (social previews), JSON-LD `headline`/`description`, canonical URL, robots meta, sitemap, localization.

## Volatility

The principle is durable. Character/pixel limits, SERP rewriting, and snippet presentation are platform behavior and should be treated as heuristics, not standards.

---

# `HTML.06.02` — Canonical URL `[P1]`

## Precise definition

A canonical URL is the preferred URL declared for a page’s content, using:

```html
<link rel="canonical" href="https://example.com/preferred-url">
```

or the HTTP header equivalent:

```http
Link: <https://example.com/preferred-url>; rel="canonical"
```

It tells crawlers which URL should represent duplicate or variant content. It is a **hint**, not a redirect and not a guaranteed directive. One valid canonical per page; every indexable page should normally self-canonicalize.

## Plain-language model

“Among these near-identical addresses, this is the one I want treated as the main copy.”

It does not move users. It advises search engines how to consolidate signals.

## How it works

1. A crawler discovers multiple URLs serving the same or similar content.
2. The canonical tag identifies the preferred URL.
3. The search engine may consolidate link and ranking signals to that URL and choose it as the canonical.
4. The search engine may ignore the hint and choose another URL based on content, internal links, sitemaps, redirects, hreflang, or other signals.
5. The canonical does not redirect, block indexing, or remove the source URL.

## When and where

- On every indexable page as a self-referencing canonical.
- For duplicate variants: tracking parameters, print views, sorting/filtering, case variants, trailing-slash variants, `www`/non-`www`, HTTP/HTTPS, `index.html` vs `/`, syndicated copies.
- For intentional cross-domain syndication: point to the original publisher.
- Do **not** use it as a redirect, a deindexing tool, a way to hide thin content, or a way to collapse paginated pages into page 1.
- Do **not** merge distinct language or product variants that have their own unique value.
- Place it in `<head>`, server-rendered, with an absolute URL that matches the sitemap, internal links, `og:url`, hreflang, and structured-data URLs.

## Failure modes

- **Invalid target:** 404/410/5xx, redirect, `noindex`, auth-gated, or robots-blocked. The hint is ignored or cannot be followed.
- **Canonical chains:** `A → B → C`; weaken or invalidate the hint.
- **Multiple or conflicting canonicals:** crawlers may ignore both.
- **`noindex` + canonical:** conflicting instructions; choose one intent.
- **Pagination canonicalized to page 1:** deeper content is consolidated away.
- **hreflang mismatch:** canonicalizing all languages to one URL breaks international targeting.
- **JS-only injection:** some crawlers may not see it reliably.
- **Inconsistent references:** `og:url`, sitemap, internal links, or structured data still point to non-canonical URLs.
- **Cross-domain canonical:** may not be honored; can intentionally or accidentally transfer signals away.

## Example

```html
<link rel="canonical" href="https://example.com/products/blue-widget">
```

Pagination — correct policy:

```html
<!-- /products?page=2 -->
<link rel="canonical" href="https://example.com/products?page=2">
```

Do not point page 2+ to `/products`.

## Verification

- Exactly one absolute canonical per page, in `<head>`.
- Target returns 200 and is indexable and crawlable.
- Search Console URL Inspection: compare user-declared canonical with Google-selected canonical.
- Pagination self-canonicalizes.
- hreflang, `og:url`, sitemap, internal links, and structured-data URLs agree.
- No canonical chains, multiple tags, or `noindex` conflicts.
- For non-HTML resources, inspect the `Link` response header.

## Related

301/308 redirects, `noindex`, sitemap, hreflang, `og:url`, internal linking, Search Console URL Inspection.

## Volatility

Search engines treat canonicals as hints. Selection behavior and Search Console reporting can change; the consolidation principle is durable.

---

# `HTML.06.03` — robots meta `[P2]`

## Precise definition

`<meta name="robots" content="...">` supplies per-page crawler and indexing directives. `X-Robots-Tag` is the HTTP-header equivalent for non-HTML resources or server-level control.

Common directives include:

- `index` / `noindex`
- `follow` / `nofollow`
- `all` / `none`
- `nosnippet`
- `max-snippet`
- `max-image-preview`
- `max-video-preview`
- `noarchive`
- `noimageindex`
- `unavailable_after` (Google-specific)
- `indexifembedded` (Google-specific, for embedded content)

`robots.txt` is a separate crawl-control file, not this meta tag.

## Plain-language model

A note attached to the page: “index me or not; show a snippet or not; follow my links or not.”

It is not a lock on the door. It is an instruction that only works if the crawler can fetch and parse the response.

## How it works

1. A crawler fetches the page or resource.
2. It parses the `<head>` meta tag or the HTTP `X-Robots-Tag`.
3. It applies the directives it supports.
4. `noindex` removes or blocks the page from search results **only if the crawler can fetch it**.
5. `robots.txt` controls whether the crawler may fetch at all.
6. Snippet and preview directives influence search-result presentation.

## When and where

- `noindex` for thin, internal-search, staging, cart/checkout, expired, or legally sensitive pages.
- `noindex, follow` to exclude a page from the index while still following its links.
- `noindex, nofollow` for quarantine-like non-public pages.
- `max-snippet`, `max-image-preview`, and `max-video-preview` to control previews deliberately.
- `X-Robots-Tag` for PDFs, images, video, APIs, and other non-HTML resources.
- Private content needs authentication or network protection, not `noindex`.
- Put the meta tag in `<head>`, server-rendered in the initial HTML.

## Failure modes

- **`robots.txt Disallow` + `noindex`:** the crawler never sees the meta tag; the URL may remain indexed without content.
- **`noindex` + canonical:** mixed signals; choose one intent.
- **Slow removal:** already-indexed pages persist until recrawled; `noindex` is not instant.
- **JS-injected meta:** some crawlers may miss it.
- **Multiple/conflicting tags:** parser behavior becomes unpredictable.
- **Unsupported directives:** not every crawler supports every token; `unavailable_after` and `indexifembedded` are Google-specific.
- **Misunderstood semantics:** `nofollow` is a hint; `nosnippet` does not prevent scraping; `noarchive` is not deletion; `noimageindex` is not copyright protection.
- **Auth pages returning 200:** a login shell can get indexed if it is served with a success status.
- **Security misconception:** `noindex` is not access control; sensitive data may already be exposed.

## Example

```html
<!-- Crawlable, excluded from index, links still followed -->
<meta name="robots" content="noindex, follow">
```

```http
# Non-HTML resource or server-level control
X-Robots-Tag: noindex, noarchive
```

Conflict to avoid:

```text
# robots.txt
Disallow: /private/

# page also contains:
<meta name="robots" content="noindex">
```

## Verification

- View source and response headers.
- Search Console URL Inspection: crawlability, rendered HTML, indexing status.
- `site:` checks and URL queries.
- Robots meta / `X-Robots-Tag` testers.
- Confirm production has no staging directives.
- Confirm pages meant to rank are not blocked, `noindexed`, or conflicting with canonical.
- Confirm auth pages return the correct status.

## Related

`robots.txt`, sitemap, canonical, `X-Robots-Tag`, HTTP status codes, Search Console removals, `rel=nofollow`.

## Volatility

Directive support and Google-specific policies change. The distinction between crawling and indexing is durable.

---

# `HTML.06.04` — Open Graph and Twitter cards `[P1]`

## Precise definition

Open Graph meta tags use `<meta property="og:..." content="...">` and describe a page for social/link-preview consumers. Twitter/X card tags use `<meta name="twitter:..." content="...">` and describe the card format and content.

Core Open Graph properties:

- `og:title`
- `og:type`
- `og:image`
- `og:url`

Strongly recommended:

- `og:description`
- `og:site_name`
- `og:locale`
- `og:image:alt`
- `og:image:width` / `og:image:height` / `og:image:type`

Twitter/X card:

- `twitter:card` with a valid value such as `summary` or `summary_large_image`
- `twitter:title`
- `twitter:description`
- `twitter:image`
- `twitter:image:alt`
- `twitter:site`
- `twitter:creator`

## Plain-language model

A **business card for a link**. When someone pastes the URL into a chat or social app, these tags decide the headline, blurb, and thumbnail.

## How it works

1. A social or messaging platform fetches the URL’s initial HTML.
2. It parses Open Graph and Twitter card tags in `<head>`.
3. It fetches the preview image separately.
4. It caches the preview.
5. It renders a card according to platform-specific rules.

Many social crawlers do not execute JavaScript. Server-rendering the tags is essential.

## When and where

- Every publicly shareable page: homepage, articles, products, docs, landing pages, profiles.
- In `<head>`, server-rendered in the initial HTML.
- Image: absolute HTTPS URL, publicly reachable, correct MIME type, not auth/WAF/hotlink-protected.
- `og:url` should match the page’s canonical URL.
- Use `article` properties for articles, `website` for general pages, and type-specific properties where supported.
- Localize the tags for each language/region.

## Failure modes

- **JS-only tags:** social crawlers see no metadata; preview is blank or generic.
- **Relative image URL:** some parsers cannot resolve it.
- **Inaccessible image:** 403/404, auth, WAF/CDN bot blocking, hotlink protection, expired signed URL, slow timeout, unsupported format, wrong size.
- **Wrong dimensions/crop:** faces or text are cut off on some platforms.
- **Cache staleness:** old preview persists after tags change.
- **Duplicate/conflicting tags:** parser may choose an unexpected value.
- **Attribute mistakes:** `name` vs `property`; tags in `<body>` ignored by some parsers.
- **`og:url` mismatch:** shares point to an alternate URL.
- **Missing `og:type` or alt text.**
- **Platform differences:** image specs, cache behavior, card formats, and validator tools vary.

## Example

```html
<meta property="og:type" content="article">
<meta property="og:title" content="Invoice automation for freelancers">
<meta property="og:description" content="Create, send, and track invoices in minutes.">
<meta property="og:url" content="https://example.com/invoicing">
<meta property="og:image" content="https://example.com/og/invoicing.jpg">
<meta property="og:image:alt" content="Invoice dashboard with three paid invoices">

<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Invoice automation for freelancers">
<meta name="twitter:description" content="Create, send, and track invoices in minutes.">
<meta name="twitter:image" content="https://example.com/og/invoicing.jpg">
<meta name="twitter:image:alt" content="Invoice dashboard with three paid invoices">
```

## Verification

- Inspect raw HTML, not only the rendered DOM.
- Use platform preview/debug tools where available.
- Paste the URL into chat apps and check the preview.
- Verify image status, MIME type, dimensions, and public accessibility.
- Refresh the platform cache after changes.
- Confirm canonical URL equals `og:url`.
- Check for duplicate or conflicting tags.
- Check mobile and desktop crops.

## Related

`<title>` and meta description, canonical URL, JSON-LD structured data, image formats and optimization, social platform crawlers.

## Volatility

High. Platform image specifications, cache behavior, card formats, and validator tools change frequently. The principle — complete, server-rendered, public preview metadata — is durable.

---

# `HTML.06.05` — Structured data `[P2]`

## Precise definition

Structured data is machine-readable markup that uses a shared vocabulary — usually schema.org — to describe entities, properties, and relationships on a page.

Google supports:

- JSON-LD (recommended)
- Microdata
- RDFa

JSON-LD is a `<script type="application/ld+json">` block containing a JSON object or array with `@context`, `@type`, properties, `@id`, and optionally `@graph`.

## Plain-language model

A **machine-readable fact sheet** attached to the page:

> “This is a product; here is its price. This is an article; here is its author. This is a breadcrumb; here is the path.”

It helps machines understand what the page represents.

## How it works

1. A search engine parses JSON-LD, Microdata, or RDFa.
2. It validates types and properties against supported rich-result guidelines.
3. It may use the markup for rich results, entity understanding, or other surfaces.
4. Rich results are **eligibility**, not a guarantee. Display depends on type, quality, query, region, device, and policy.
5. Markup must match visible page content.

## When and where

- Pages that genuinely represent supported entities: `Product`, `Article`, `Organization`, `BreadcrumbList`, `WebSite`, `LocalBusiness`, `Event`, `Recipe`, `VideoObject`, `Course`, `JobPosting`, `FAQPage`.
- Server-render the JSON-LD in the initial HTML, in `<head>` or `<body>`.
- Use stable `@id` values and `@graph` for multiple entities.
- Do not mark up hidden or fake content, fake reviews, or content not on the page.
- Do not expect FAQ rich results for most sites — Google restricted them in 2023 to authoritative government and health sites.
- Do not expect HowTo rich results — Google deprecated them.

## Failure modes

- **Invalid JSON:** trailing commas, comments, unescaped quotes, invalid control characters → entire block ignored.
- **Missing or wrong properties:** required fields absent; wrong `@type`; wrong nesting.
- **Mismatch with visible content:** price, availability, rating, author, or date differs from the page.
- **Hidden or fake content:** violates guidelines; can lead to manual actions.
- **Duplicate or conflicting blocks:** inconsistent `@id`s; multiple competing entities.
- **Broken or relative URLs:** image/page URLs fail.
- **Wrong formats:** dates not ISO 8601; wrong currency codes.
- **Fake or self-serving reviews:** not allowed for Organization/LocalBusiness; reviews must be genuine and visible.
- **JS-only injection:** some consumers may miss it.
- **Retired or restricted rich-result types:** FAQ, HowTo, sitelinks search box.
- **Validation gap:** Rich Results Test does not cover all schema.org validity issues.

## Example

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Article",
  "headline": "Invoice automation for freelancers",
  "image": ["https://example.com/og/invoicing.jpg"],
  "datePublished": "2026-01-15",
  "dateModified": "2026-01-20",
  "author": { "@type": "Person", "name": "Alex Doe" },
  "publisher": {
    "@type": "Organization",
    "name": "Acme",
    "logo": { "@type": "ImageObject", "url": "https://example.com/logo.png" }
  }
}
</script>
```

## Verification

- Google Rich Results Test.
- Schema Markup Validator.
- Search Console Enhancements reports.
- Compare every value with visible content.
- Validate URLs and images.
- Test `@graph` entities and `@id` references.
- Re-check after template or CMS changes.

## Related

Semantic HTML, headings, breadcrumbs, `<time datetime>`, canonical URL, Open Graph/Twitter cards, content quality.

## Volatility

High. Rich-result types and eligibility rules change frequently. Treat structured data as durable entity description, not as a guaranteed SERP feature.

---

# `HTML.06.06` — Crawlability `[P2 — arguably P1]`

## Precise definition

Crawlability is the property that search engines can **discover, fetch, render/parse, and pass a page’s primary content and links to the indexing system**.

It is distinct from indexability. The pipeline is:

```text
discovery → robots.txt check → HTTP fetch → rendering → extraction/indexing/canonicalization
```

## Plain-language model

**Can a bot find the page, open it, see the content, and follow its links?**

If not, nothing else in SEO matters.

## How it works

1. **Discovery:** internal links, external links, sitemaps, redirects.
2. **Robots check:** `robots.txt` allows or blocks fetching.
3. **Fetch:** server returns status, headers, and HTML.
4. **Rendering:** crawler renders HTML/CSS/JS if needed. Rendering may be deferred and is not guaranteed for every script.
5. **Extraction:** primary content and `<a href>` links are parsed.
6. **Indexing:** canonical, `noindex`, status codes, and content quality determine the outcome.

## When and where

- Every public indexable site, especially SPAs, headless CMS, e-commerce, pagination, infinite scroll, international sites, and migrations.
- Server returns real HTML for every route.
- Primary content is present in the initial HTML.
- Navigation uses real `<a href>` links.
- `robots.txt` at the origin root.
- XML sitemap at the root or declared in `robots.txt`.
- Correct routing and HTTP status codes.
- Internal linking and crawlable pagination.

## Failure modes

- **Client-only shell:** `<div id="root"></div>` with no primary content; rendering may be delayed or incomplete.
- **JS-only links/buttons:** `onclick`, `href="#"`, `javascript:`; crawlers do not click handlers.
- **Hash routing:** fragments are not separate server URLs.
- **`robots.txt` blocking CSS/JS/images:** crawler sees a broken or unstyled page.
- **`Disallow: /` leaked to production:** the site disappears from search.
- **Sitemap errors:** contains `noindex`, 404, redirect, or non-canonical URLs.
- **Soft 404s:** error page returns 200.
- **Redirect chains/loops:** waste crawl budget and lose signals.
- **WAF/rate limits:** bot protection blocks crawlers.
- **Content behind interaction:** tabs, load-more, infinite scroll without crawlable URLs.
- **Lazy images with only `data-src`:** crawler may not load them.
- **Critical content only in canvas/video/iframe:** not available as text.
- **Auth/login pages returning 200:** login shell may be indexed.
- **Tool misconception:** Lighthouse/SEO score is not index status.

## Example

```html
<nav aria-label="Primary">
  <a href="/pricing">Pricing</a>
</nav>
<main>
  <h1>Invoice automation for freelancers</h1>
  <p>Create, send, and track invoices in minutes.</p>
</main>
```

```text
# robots.txt
User-agent: *
Allow: /
Disallow: /admin/
Sitemap: https://example.com/sitemap.xml
```

```xml
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://example.com/pricing</loc>
  </url>
</urlset>
```

## Verification

- `curl -I` for status and headers.
- View source with JavaScript disabled.
- Search Console URL Inspection: HTML, screenshot, rendered page.
- Page Indexing report.
- Sitemaps report.
- Robots.txt tester.
- Crawl Stats and server logs.
- Test deep routes and navigation links.
- Check status codes and redirects.
- Confirm CSS/JS/images are not blocked.

## Related

SSR/SSG/CSR, rendering, sitemaps, `robots.txt`, canonical, status codes, internal linking, mobile-first indexing, Core Web Vitals, accessibility.

## Volatility

Medium. Crawler rendering capability and tool interfaces change; the crawl → render → index principle is durable.

---

# `HTML.06.07` — Semantic URL structure `[P2]`

## Precise definition

A URL consists of:

- scheme (`https`)
- host (`example.com`)
- path (`/products/blue-widget`)
- query (`?page=2&sort=price`)
- fragment (`#section`)

A semantic URL is a readable, stable, shareable identifier whose path reflects content or hierarchy, usually lowercase and hyphen-separated.

Query strings represent functional state: search, filters, sorting, pagination. Fragments are client-side and are not sent to the server. IDs are opaque identifiers; slugs are human-readable labels.

## Plain-language model

The URL is the page’s **address**. A good address is easy to read, say, remember, and share — and it should not change without forwarding mail.

## How it works

1. The URL identifies the resource to browsers, crawlers, and users.
2. The path conveys hierarchy and topic.
3. The query conveys state.
4. Canonical tags and redirects normalize variants.
5. Search engines discover and crawl URLs; stable URLs preserve links, bookmarks, and QR codes.
6. Changing a public URL requires a 301 or 308 permanent redirect and updated references.

## When and where

- At information-architecture and routing design time.
- New pages, products/categories, blogs, docs, international paths, migrations.
- Use slugs for descriptive content.
- Use IDs or ID+slug where stable identity matters.
- Use query strings for real functional state.
- Normalize case, trailing slash, `www`, HTTPS, and `index.html`.
- Use 301s for permanent URL changes; 302/307 only for temporary changes.

## Failure modes

- **Opaque URLs:** `/p?id=88213&ref=x` looks untrustworthy and exposes schema/tracking.
- **Case/trailing-slash/`www`/HTTP/`index.html` variants:** duplicate content and split signals.
- **Parameter-order variants:** `?a=1&b=2` vs `?b=2&a=1` create duplicates.
- **Tracking/session/PII in URLs:** leaks into logs, history, and referrers.
- **Slug changes without 301s:** 404s, broken links, lost equity.
- **302 for permanent moves:** wrong signal.
- **Redirect chains/loops:** waste crawl budget.
- **Redirect-to-homepage:** breaks relevance.
- **Treating query strings as inherently bad:** breaks pagination/filters/search.
- **Banning IDs when stable identity is needed.**
- **Keyword stuffing:** ugly and low-value.
- **Inconsistent i18n:** language path confusion.
- **SPA clean URLs without server routing:** deep links return 404 or empty shell.
- **Copy artifact:** the Pictures copy line 1103 backslash sequence is not a real URL.

## Example

```text
Good:
https://example.com/invoicing/automation
https://example.com/products/blue-widget
https://example.com/search?q=invoice
https://example.com/products?page=2

Avoid:
https://example.com/p?id=88213&ref=x
https://example.com/Products/Blue_Widget/?utm_source=email
```

```http
HTTP/1.1 301 Moved Permanently
Location: https://example.com/invoicing/automation
```

## Verification

- Sitemap URLs return 200.
- Case/slash/`www`/HTTP variants normalize via 301.
- Canonical URL equals `og:url`, sitemap URL, and hreflang self-reference.
- Scan for tracking, session, and PII parameters.
- Renamed URLs return 301.
- Check 404 logs and redirect chains.
- Test SPA deep links and copy/paste sharing.

## Related

Canonical URL, redirects, sitemaps, hreflang, `og:url`, JSON-LD URLs, internal links, analytics parameters, privacy/security.

## Volatility

Low–medium. URL keyword weight and search-engine parameter handling evolve; stability and readability remain.

---

## Cross-concept failure matrix

| Pattern | Symptom | Fix |
|---|---|---|
| `robots.txt Disallow` + `noindex` | URL indexed without content; directive unseen | Allow crawling until deindexed; use auth for privacy |
| `noindex` + canonical | Conflicting signals | Choose one intent |
| Canonical target is `noindex`/404/redirect | Canonical ignored | Point to a 200, indexable, crawlable URL |
| Pagination canonicalized to page 1 | Deep content hidden | Self-canonicalize each paginated page |
| Tracking params in internal/OG/sitemap URLs | Variant dilution | Canonicalize or normalize; update links |
| JS-only title/canonical/robots/OG/JSON-LD | Missing metadata to crawlers | Server-render in initial HTML |
| OG image blocked/auth/relative | Blank or gray preview | Public absolute image URL |
| SPA client-only shell | Empty indexing; broken deep links | SSR/SSG + real links + server routing |
| Slug change without 301 | 404s and lost equity | 301 old → new; update all references |
| FAQ/HowTo rich-result expectation | No rich result | Treat as understanding markup; check eligibility |
| Staging `noindex`/`Disallow` in production | Site drops from index | Auth staging; deploy checks; post-launch inspection |

---

## Analysis checklist

1. Can a crawler fetch primary content **without executing JavaScript**?
2. Does every indexable page have a unique title, description, and canonical?
3. Does every canonical target return **200** and allow indexing and crawling?
4. Is every `noindex` page crawlable, intentional, and not also canonicalized?
5. Are Open Graph/Twitter tags server-rendered, complete, and using public absolute images?
6. Does structured data match visible content and pass both validators?
7. Do sitemaps contain only canonical, 200, indexable URLs?
8. Are URL variants normalized with 301s, and are tracking/session/PII parameters removed?
9. Are CSS/JS/images allowed for rendering, and are deep routes server-routed?
10. Are staging directives absent from production templates?

---

## Standards and official references

**HTML and accessibility**

- WHATWG HTML — `<title>`: https://html.spec.whatwg.org/multipage/semantics.html#the-title-element
- WHATWG HTML — `<meta>`: https://html.spec.whatwg.org/multipage/semantics.html#the-meta-element
- WHATWG HTML — links: https://html.spec.whatwg.org/multipage/links.html
- WCAG 2.2 — 2.4.2 Page Titled: https://www.w3.org/WAI/WCAG22/Understanding/page-titled.html
- MDN — `<title>`: https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/title
- MDN — `<meta>`: https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/meta

**URLs, HTTP, robots, sitemaps**

- WHATWG URL Standard: https://url.spec.whatwg.org/
- RFC 9110 — HTTP Semantics: https://www.rfc-editor.org/rfc/rfc9110
- RFC 6596 — Canonical link relation: https://www.rfc-editor.org/rfc/rfc6596
- RFC 9309 — Robots Exclusion Protocol: https://www.rfc-editor.org/rfc/rfc9309
- Sitemaps protocol: https://www.sitemaps.org/protocol.html
- Google — robots.txt: https://developers.google.com/search/docs/crawling-indexing/robots/intro
- Google — robots meta tag: https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag
- Google — canonical URLs: https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls
- Google — block indexing: https://developers.google.com/search/docs/crawling-indexing/block-indexing
- Google — sitemaps: https://developers.google.com/search/docs/crawling-indexing/sitemaps/overview

**Search appearance and structured data**

- Google — title links: https://developers.google.com/search/docs/appearance/title-link
- Google — snippets: https://developers.google.com/search/docs/appearance/snippet
- Google — structured data intro: https://developers.google.com/search/docs/appearance/structured-data/intro-structured-data
- Google — structured data policies: https://developers.google.com/search/docs/appearance/structured-data/sd-policies
- Schema.org: https://schema.org/
- Schema Markup Validator: https://validator.schema.org/
- Google Rich Results Test: https://search.google.com/test/rich-results

**Social metadata**

- Open Graph Protocol: https://ogp.me/
- X/Twitter Cards documentation: https://developer.x.com/en/docs/x-for-websites/cards/overview/abouts-cards

**Crawling, rendering, and tooling**

- Google — JavaScript SEO basics: https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics
- Google — SEO starter guide: https://developers.google.com/search/docs/fundamentals/seo-starter-guide
- Google Search Console: https://search.google.com/search-console/about
- web.dev — Core Web Vitals: https://web.dev/vitals/

> Platform policies and rich-result availability change. The links above are starting points; re-check the current official documentation before making irreversible SEO decisions.

---

## Bottom line

- All seven concepts are present and directionally correct.
- The durable layer is HTML/HTTP/URL mechanics, crawl → render → index separation, visible-content alignment, and stable identity.
- The volatile layer is platform policy, rich-result availability, social-card specifications, and heuristic limits.
- The highest-impact corrections are: title/description are heuristics; canonical is a hint; `noindex` must be crawlable and is not security; Open Graph needs complete server-rendered tags and alt text; structured data must match visible content and rich results are not guaranteed; `robots.txt` controls crawling, not indexing; query strings are legitimate URL state.
- The only outright source defect is the Pictures copy’s backslash artifact at line 1103.