HTML-05 — Tables, lists, details/dialog: deep reference
Source: reference/02-html-semantics.md — §5, concepts HTML.05.01–`HTML.05.09`.

Scope: deep mechanics, contracts, why/where/if-not consequences, failure taxonomy, implementation rules, examples, verification, composite architecture, and future-platform notes.

Relationship to the other file: HTML-05-tables-lists-details-dialog-detailed-reference.md is the concept-by-concept detailed reference. This file is the deeper engineering reference: it explains how each pattern works internally, how it fails at the HTML/accessibility-tree/AT/interaction layers, and how to verify it.

Accuracy baseline
These are the corrected, precision-safe statements used throughout this file.
#	Topic	Correct statement
1	ARIA grid	aria-rowcount / aria-colcount are optional; use them when rows/columns are virtualized or not all present in the DOM
2	ARIA grid structure	A grid needs rows + gridcells; columnheader / rowheader are used when the widget has headers
3	WCAG 1.4.10	Data tables are the 2D-layout exception; they may scroll, but information must remain reachable and the page itself must not require 2D scrolling
4	colspan	"The HTML attribute is lowercase colspan; colSpan is the DOM property; colspan=""0"" is invalid"
5	scope	Author values are row, col, rowgroup, colgroup; omitted/invalid falls back to auto inference
6	Skeletons / selection	"Skeletons use aria-hidden=""true""; indeterminate is a property, not an HTML attribute"
7	<dialog>	showModal() is modal; show() / open is non-modal; a heading alone does not name a dialog; focus return must be tested/restored
8	Bulk select	Guard the zero-row case (0 === 0 must not check “select all”); if the bulk bar hides while focused, move focus first
9	Lists / disclosure	<menu> is also a list container; <summary> should be first child; without one, the browser supplies a default label
10	Styling caveats	list-style:none list semantics in Safari must be tested; tabular figures depend on font support
The four contracts
Every §5 concept converts a visual convention into a programmatic contract.
Contract	Question it answers	Concepts
Semantic	What is this content?	05.01, 05.02, 05.08, 05.09
Relationship	What belongs to what?	05.01, 05.04, 05.07
State	What condition is it in?	05.05, 05.06, 05.07, 05.09
Interaction	How is it operated?	05.02, 05.03, 05.06, 05.07
A failure in one contract cascades: missing semantics → wrong AT mode → wrong interaction → wrong decision.
1. HTML.05.01 — caption and scope [P0]
Definition. <caption> names the table; <th scope="col|row|colgroup|rowgroup"> binds header cells to the cells they describe; <thead> / <tbody> group rows; irregular tables use headers / id.

What it is — mechanics
A table is a matrix plus a relationship graph. The browser builds table → row group → row → cell; <th> becomes columnheader or rowheader; scope tells assistive technology which cells the header applies to. When a user lands on a data cell, AT computes the applicable headers and announces them with the value.
- <caption> — the table’s visible title and accessible name. It must be the first child of <table>; one per table. ARIA naming (aria-labelledby / aria-label) takes precedence if present, so keep them consistent.
- <th> — a header cell. scope values: col (column below), row (row after), colgroup (column group), rowgroup (row group). Omitted/invalid → auto; the browser infers from position and group heuristics.
- <thead> / <tbody> / <tfoot> — row groups. They organize rows and enable rowgroup / colgroup scoping; they do not bind headers alone.
- headers + id — explicit associations for irregular rowspan / colspan: <td headers="row-header col-header">. headers overrides inferred scope for that cell.
- abbr on <th> — a short header label; support varies, so never the only label.
- The obsolete summary attribute is not a caption replacement.
Why we use it
- The user’s core question is “what does this number mean?” Headers are the meaning.
- Screen readers compute headers per cell; without them, values are announced in isolation.
- The caption names the table on entry and in table lists.
- scope is declarative, needs no JavaScript, and survives sorting/filtering.
- headers / id covers what position-based inference cannot.
- Machine readability for AI, export, reader modes, and automated audits.
- WCAG 1.3.1 Info and Relationships (A).
Where we use it
Financial statements, pricing and comparison tables, dashboards, analytics, schedules, timetables, sports stats, invoices, inventory, admin data, research data, and any table with more than one data column.
If we don’t use it — what happens
Layer	Consequence
Accessibility tree	Table may exist without a name; header roles may exist without correct associations
Screen reader	Values announced without context; complex tables misread; table navigation becomes guesswork
Keyboard	Navigation works mechanically, but announced context is missing
Visual / cognitive	Sighted users rely on position; zoom, reflow, or card layouts break position
Data / AI	Extraction loses column labels; values map to wrong fields
Legal / business	WCAG failure; financial, medical, or safety data can be misread
Where it fails — failure taxonomy
- Authoring: caption missing, not first, or duplicated; empty <th>; <th> only for bold styling; <td> used as a row header; wrong scope direction; complex spans without headers / id; duplicate or missing IDs; aria-label contradicting the caption; scope on <td>.
- CSS: display:contents or flex/grid on table elements can strip semantics in some engines; role="presentation" on a data table removes meaning.
- JS/state: columns added or reordered without updating headers / scope; sorting that moves cells but not header IDs; dynamic tables rendered without captions.
- AT/browser: nested tables without their own captions; visually hidden caption with no visible alternative; inconsistent abbr support; reader modes flattening table structure.
Rules that must hold
- One <caption>, first child; caption-side may move it visually without changing the name.
- <th> only for headers; scope points in the correct direction.
- Use headers / id when spans make position-based inference unreliable.
- abbr is supplementary, never the only label.
- aria-describedby can add a long description; it is not a caption replacement.
- Do not use layout tables for data or data tables for layout.
Example
<table>
  <caption>Monthly revenue by region (USD)</caption>
  <thead>
    <tr>
      <th scope="col">Region</th>
      <th scope="col">Q1</th>
      <th scope="col">Q2</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th scope="row">Europe</th>
      <td>120,000</td>
      <td>135,000</td>
    </tr>
  </tbody>
</table>
Complex cell: <td headers="widget q1">10</td>.
Verification
Accessibility tree shows a named table with correct header roles; screen-reader table mode announces caption + header per cell; axe th-has-data-cells, scope-attr-valid, td-headers-attr; test a table with rowspan / colspan.
2. HTML.05.02 — Tables vs grids [P1]
Definition. Native <table> is for data with headers; CSS Grid/Flexbox is for layout; ARIA role="grid" is only for interactive, keyboard-navigable, spreadsheet-like widgets.

What it is — mechanics
“Grid” names three different things:
Thing	Purpose	Required behaviour
Native <table>	Static tabular data	Header/cell relationships; normal table navigation
CSS Grid / Flexbox	Layout	No table semantics; responsive reflow
"ARIA role=""grid"""	Interactive composite widget	Rows + gridcells; one tab stop; arrow-key navigation; optional aria-rowcount / aria-colcount for virtualization; headers only when the widget has headers
An ARIA grid is a keyboard contract, not a visual style:
- Required: role="grid", rows, gridcells, accessible name, keyboard model.
- Optional: aria-rowcount / aria-colcount (when the DOM does not contain all rows/columns), aria-rowindex / aria-colindex (1-based), aria-readonly, aria-multiselectable, aria-selected.
- Keyboard: single tab stop; arrows move between cells; Home/End row ends; Ctrl+Home/End grid ends; Page Up/Down optional; Enter/F2 edit; Escape exits edit; Space selects; Tab exits.
- Focus management: roving tabindex or aria-activedescendant.
- display:contents on <tr> / <td> and flex/grid on table elements can alter or strip semantics in some engines.
Why we use it
- Semantics choose the AT navigation mode: table mode, browse mode, or grid/application mode.
- Native tables give relationships for free; div data tables require rebuilding all of it in ARIA.
- CSS layout gives responsiveness; tables are rigid by design.
- ARIA grid gives keyboard operation for genuinely interactive data.
- Maintenance and performance: native behaviour is browser-maintained; hand-rolled grids are expensive.
- Machine readability for AI, export, and automation.
- WCAG 1.3.1, 1.3.2, 4.1.2.
Where we use it
- Native table: financials, pricing, schedules, stats, invoices, inventory.
- CSS Grid/Flexbox: page skeletons, card grids, dashboards, forms, galleries, navigation.
- ARIA grid: spreadsheets, editable data grids, virtualized tables with cell interaction, calendar widgets, some command palettes.
If we don’t use it — what happens
Layer	Consequence
Accessibility tree	Layout table announced as data; div data table has no roles/headers; grid lacks required roles/states
Screen reader	“Table with 12 columns” for navigation; unstructured text for div data; grid mode without keyboard support
Keyboard	Cannot navigate div cells; grid without arrows/focus management is stuck
Visual / responsive	Rigid table layout breaks reflow; display changes can silently break semantics
Data / AI	Headers and relationships lost; extraction unreliable
Legal / business	WCAG failures; rewrites become expensive
Where it fails — failure taxonomy
- Authoring: layout <table>; <div> data table; role="grid" on static content; role="presentation" on data; table used for spacing.
- CSS: display:contents; flex/grid on table elements untested; nested layout tables.
- JS/state: grid without keyboard/name; missing aria-rowcount / aria-colcount when virtualized; missing aria-rowindex / aria-colindex; focusable widgets inside cells complicating navigation.
- AT/browser: grid mode expectations unmet; reader modes flattening; inconsistent display handling.
Rules that must hold
- Native <table> for data; CSS for layout; ARIA grid only for interactive, keyboard-navigable widgets.
- Name every grid with aria-label / aria-labelledby.
- Use aria-rowcount / aria-colcount only when the DOM does not contain all rows/columns.
- Do not apply role="presentation" to a table that conveys meaning.
- Test display changes in the accessibility tree, not just visually.
Example
<!-- Layout: no table semantics -->
<main class="layout">
  <nav aria-label="Main">…</nav>
  <section aria-labelledby="reports-title">
    <h1 id="reports-title">Reports</h1>
  </section>
</main>
.layout { display: grid; grid-template-columns: 240px 1fr; }
<!-- Data: native table -->
<table>
  <caption>Open invoices</caption>
  <thead>
    <tr><th scope="col">Invoice</th><th scope="col">Amount (USD)</th></tr>
  </thead>
  <tbody>
    <tr><th scope="row">INV-123</th><td>1,250.00</td></tr>
  </tbody>
</table>
Verification
AX tree shows table only for real data; layout exposes main / navigation / region; grid responds to arrows, Home/End, Enter/F2/Escape; grid announces its name and dimensions.
3. HTML.05.03 — Responsive table patterns [P0]
Definition. A responsive table keeps data reachable at narrow widths through a focusable, named scroll region, labeled stacked cards, or priority columns with a reveal path — never by clipping or hiding data without access.

What it is — mechanics
overflow-x: auto creates a scroll container. Scrollability and keyboard focusability are separate: a div can scroll with a trackpad and be unreachable by Tab. tabindex="0" makes it focusable; role="region" + aria-label names it. Sticky positioning creates a stacking context, so sticky cells need a background and z-index. Focus scrolling must not place the focused cell underneath the sticky column.

Three patterns:
1. Horizontal scroll region — preserves table semantics; wrapper is focusable and named; sticky first column/header; focus-safe padding.
2. Labeled stacked cards — each value gets an explicit label; expose only one structured view to AT.
3. Priority columns — hide secondary columns at breakpoints; provide a reveal path for hidden data.
Additional mechanics:
- overflow-y: visible with overflow-x: auto computes to auto; manage both axes.
- position: sticky sticks within the nearest scrolling ancestor.
- border-collapse: collapse can make sticky borders unreliable; use border-collapse: separate.
- scroll-padding on the container and scroll-margin on cells keep focused cells clear of sticky elements.
- WCAG 1.4.10 Reflow (AA) permits 2D scrolling for data tables; the page itself must not require 2D scrolling.
Why we use it
- Tables are wider than phones; 320–360px viewports and 400% zoom are normal conditions.
- Keyboard users need a focusable scroll container.
- Screen-reader users need table semantics preserved.
- Sticky headers/columns preserve context.
- Hidden priority columns need a reveal path.
- WCAG 1.4.10 and 2.1.1.
Where we use it
Mobile admin dashboards, CRM, order/invoice lists, analytics, pricing/comparison, financial tables, schedules, inventory, email clients, embedded dashboards, and any wide table on narrow screens.
If we don’t use it — what happens
Layer	Consequence
Visual	Page overflows; cells clipped; columns disappear off-screen
Keyboard	Scroll container unreachable; hidden columns cannot be reached
Screen reader	Div conversion loses headers; duplicate views double-read
Focus	Sticky column covers focus; focus ring clipped by overflow
Data	Priority columns hidden with no reveal path become silent data loss
Localization	Sticky side and alignment break in RTL
Business	Mobile admin tasks fail; users switch to desktop or abandon
Where it fails — failure taxonomy
- Authoring: no tabindex / role / label; tabindex="-1"; unnamed region; overflow:hidden; no caption.
- CSS: sticky covering focus; no background; border-collapse:collapse; table min-width overflowing the page; white-space:nowrap everywhere; nested scroll containers; clipped focus ring; RTL not mirrored.
- JS/state: both table and card views exposed to AT; display:none hiding necessary data; no reveal path.
- AT/browser: scroll container not focusable; semantics lost after display changes.
Rules that must hold
- Wrapper: role="region", aria-label, tabindex="0", visible :focus-visible outline.
- overflow-x: auto; overscroll-behavior-inline: contain;
- Sticky first column: position: sticky; inset-inline-start: 0; background: Canvas; z-index: 1;
- Sticky header: apply position: sticky; top: 0 to thead th, not the whole thead.
- scroll-padding-inline-start and/or scroll-margin-inline-start sized to the sticky column.
- Use border-collapse: separate if sticky borders misbehave.
- Expose only one structured view to AT; hide the inactive one with display:none.
- Priority columns need a reveal path; never hide the only identifier column.
Example
<div class="table-scroll" role="region" aria-label="Invoices" tabindex="0">
  <table>…</table>
</div>
.table-scroll {
  overflow-x: auto;
  overscroll-behavior-inline: contain;
  scroll-padding-inline-start: 12rem;
}

.table-scroll:focus-visible {
  outline: 2px solid currentColor;
  outline-offset: 2px;
}

.table-scroll th:first-child,
.table-scroll td:first-child {
  position: sticky;
  inset-inline-start: 0;
  background: Canvas;
  z-index: 1;
}
Verification
At 320px and 400% zoom: no clipped cells; Tab reaches the container; arrow keys scroll; focus ring visible; sticky column does not cover focus; screen reader still announces headers; only one view is exposed; test RTL and print.
4. HTML.05.04 — Alignment and units [P1]
Definition. Align quantities to the end with tabular figures and consistent decimals, align text and identifiers to the start, put shared units in the column header, and use logical start / end so RTL works.

What it is — mechanics
Digits in proportional fonts have different widths; tabular figures (tnum) equalize them. Alignment conveys magnitude: quantities are compared by their right edge; identifiers are labels and should start-align. Bidi text can reorder minus signs, currency symbols, and numbers, so numeric cells in RTL layouts may need dir="ltr". Decimal points align only when values have the same number of decimal places.
- Quantities — money, percentages, measurements, counts → end-aligned, tabular figures.
- Identifiers — ZIP/postal codes, phone numbers, invoice IDs, account numbers → start-aligned.
- Text — start-aligned.
- Headers — aligned with their data: numeric headers end, text headers start.
- Units — shared unit in the header (Price (USD), Weight (kg)); otherwise per cell or a unit column.
- Dates — <time datetime="2026-01-15">15 Jan 2026</time>; ISO is sortable and unambiguous.
- Negatives — consistent minus sign or parentheses; never colour alone.
- font-variant-numeric: tabular-nums maps to OpenType tnum; font-feature-settings: "tnum" 1 is the lower-level fallback. Font support varies.
- Right alignment aligns the right edge; true decimal alignment requires padding or split integer/fraction columns.
- Locale formatting: decimal comma, thousands separators, currency placement; use Intl.NumberFormat; do not parse localized strings as numbers.
Why we use it
- Comparison is the primary task in numeric tables.
- Alignment signals type: quantities vs identifiers vs text.
- Units in headers reduce repetition and ambiguity; AT announces the header with the cell.
- Consistent decimals prevent false precision.
- Logical alignment and bidi handling make RTL correct.
- WCAG 1.3.1 for structure; 1.4.1 Use of Color if negatives are colour-only.
Where we use it
Financial tables, pricing, analytics, invoices, budgets, dashboards, sports stats, schedules, inventory, scientific/measurement data, comparison matrices, and any numeric comparison.
If we don’t use it — what happens
Layer	Consequence
Visual	Digits jitter; decimal points misalign; columns look sloppy
Cognitive	Slower scanning; misread magnitudes; false precision
Identifiers	ZIP/phone/IDs look like quantities; leading zeros lost or misread
Units	Currency/unit ambiguity; conversion errors
RTL / bidi	Alignment mirrors incorrectly; signs and currency reorder
Screen reader	Unit may never be announced if not in the header
Business	Financial misreads; trust damage; wrong decisions
Where it fails — failure taxonomy
- Authoring: proportional figures; identifiers end-aligned; units repeated; inconsistent decimals; mixed date formats; inconsistent minus/currency; header alignment mismatch; spaces/` ` for alignment.
- CSS: text-align:right in RTL; justify; numeric wrapping; font-feature-settings overriding font-variant-numeric; headers not aligned with data.
- JS/state: locale formatting vs column assumptions; currency changes without header update; sorting without reformatting.
- AT/browser: font lacks tnum; unit not announced if not in header; colour-only negatives.
Rules that must hold
- Quantities: text-align: end; font-variant-numeric: tabular-nums;
- Identifiers/text: text-align: start;
- Shared units in the header.
- Same decimal places for decimal alignment; otherwise right alignment aligns only the right edge.
- Logical start / end, not left / right.
- dir="ltr" on numeric cells in RTL contexts when sign/currency order matters.
- Do not use colour alone for negative values.
Example
.numeric {
  text-align: end;
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}

th, td {
  text-align: start;
}
Verification
Zoom 200%; test RTL; confirm the font has tabular figures; confirm decimals align when decimal places match; screen reader announces the unit from the header; negatives are distinguishable without colour.
5. HTML.05.05 — Empty and partial tables [P0]
Definition. An empty or partial table keeps its caption and headers, shows a clear state row/status with cause and action, uses the correct colspan, hides skeletons from assistive technology, and announces loading/completion via a live status.

What it is — mechanics
A table has a state machine: idle → loading → success(empty | partial | full) → error. AT needs to know which state it is in. aria-busy="true" tells AT an update is in progress; a live region announces the transition; skeleton rows are visual placeholders and must not be read as data.
- Empty state — keep caption and headers; one row with <td colspan="N"> where N equals the total column count, including checkbox/action columns; message explains cause and offers an action.
- Loading state — aria-busy="true" on the table/region; skeleton rows aria-hidden="true"; separate role="status" announces “Loading…”.
- Partial data — explicit “Not available” or “—” plus screen-reader text; distinguish “0” from “no data”.
- Error state — message + retry; role="alert" only for urgent errors.
- No results vs loading — never show “No results” before the request finishes.
- role="status" has implicit aria-live="polite" and aria-atomic="true"; the region must exist before its text changes to announce reliably.
- aria-busy="true" may delay announcements until it becomes false.
- Skeletons must not contain focusable content.
- Replacing content can drop focus; move focus to a logical target if the focused element is removed.
- SSR/streaming: initialize aria-busy correctly; avoid hydration mismatch.
Why we use it
- Empty/loading is the common real state, not an edge case.
- Users need cause and next step, not a blank rectangle.
- AT needs truthful state: loading vs empty vs error.
- Skeleton rows otherwise read as fake data.
- Structure preservation keeps caption and headers and gives the message a place to live.
- WCAG 4.1.3 Status Messages (AA) and 1.3.1.
Where we use it
Search results, filtered admin tables, dashboards, order/invoice lists, audit logs, inventory, CRM pipelines, async data, SSR/streaming UIs, and any table backed by a request.
If we don’t use it — what happens
Layer	Consequence
Visual	Blank rectangle; no explanation; no action
Screen reader	Silence, or skeleton rows read as real data; loading completion not announced
Keyboard / focus	Replacing content drops focus; user loses their place
Data	Blank cells read as zero/unknown/N/A indiscriminately
State	aria-busy stuck; skeleton and empty state together; “No results” during loading
Business	Support tickets (“table is broken”); duplicate submissions; trust loss
Where it fails — failure taxonomy
- Authoring: blank rectangle; no action; wrong colspan; colspan="0"; headers removed; blank <td>; error without retry.
- CSS: skeleton + empty together; shimmer ignoring reduced motion; focus lost; empty state display:none while needed.
- JS/state: loading not announced; “No results” during loading; aria-busy stuck; status created with text; duplicate live regions; stale summary.
- AT/browser: skeletons read; status inside table causing navigation confusion; focus dropped.
Rules that must hold
- Keep caption and headers in every state.
- colspan="N" must equal the total column count; never 0.
- aria-busy="true" while loading; skeletons aria-hidden="true"; separate role="status".
- On completion: set aria-busy="false" and update the status text.
- Missing value: visible “—” plus .sr-only “Not available”; distinguish “0” from “no data”.
- Error: message + retry; role="alert" only for urgent errors.
- Preserve focus; if the focused element is removed, move focus to a logical target.
Example
<table aria-busy="true">
  <caption>Invoices</caption>
  <thead>…</thead>
  <tbody aria-hidden="true">
    <tr><td colspan="5"><span class="skeleton"></span></td></tr>
  </tbody>
</table>
<p role="status">Loading invoices…</p>
<tr>
  <td colspan="5">
    <p>No invoices match these filters.</p>
    <button type="button">Clear filters</button>
  </td>
</tr>
<td>
  <span aria-hidden="true">—</span>
  <span class="sr-only">Not available</span>
</td>
Verification
Screen reader on loading, empty, loaded, and error states; colspan matches columns; status announced; skeletons not read; reduced motion stops shimmer; retry works; focus is not lost.
6. HTML.05.06 — dialog element [P1]
Definition. <dialog> opened with showModal() is a native modal: named via aria-labelledby / aria-label, focus-contained, Escape-closable, backdrop-styled, and focus returned to the opener; show() / open is non-modal.

What it is — mechanics
<dialog> enters the top layer. showModal() additionally makes the rest of the document inert, adds ::backdrop, moves focus inside, and routes Escape through the cancel event. show() / open is non-modal: no backdrop, no inertness, no focus containment. dialog takes its name from the author; a heading inside is content, not the name. form method="dialog" closes the dialog and sets returnValue from the submit button.
- Name — aria-labelledby the heading or aria-label.
- Description — aria-describedby.
- Close — close button, form method="dialog", Escape, optional backdrop click.
- Focus — autofocus on the intended control; Cancel for destructive confirmations; first field for forms.
- role="alertdialog" — urgent confirmations; name + description; least destructive focus.
- Scroll lock — inertness does not necessarily stop background scrolling; test and lock if needed.
- Focus return — store the opener and restore focus on close; test, do not assume.
- Focus algorithm: first focusable element in tree order, or the dialog itself; autofocus takes precedence.
- cancel is cancelable; preventing it keeps the dialog open. close fires after close.
- form method="dialog" sets returnValue from the submit button; reset it before opening.
- showModal() on an already-open non-modal dialog throws.
- Backdrop click is not native; implement deliberately; avoid for destructive actions.
Why we use it
- The modal contract is hard to build: focus containment, background inertness, Escape, backdrop, top layer, focus return.
- Naming makes the surface understandable.
- Focus return preserves context.
- Destructive confirmations prevent data loss.
- Fewer bugs and less JavaScript than a custom modal.
- WCAG 2.1.1, 2.4.3, 2.1.2, 4.1.2.
Where we use it
Delete/publish/discard confirmations, settings/preferences, forms, media/lightboxes, onboarding, command palettes, and mobile navigation drawers where a modal is appropriate.
If we don’t use it — what happens
Layer	Consequence
Keyboard	Tab escapes behind; background interactive; no Escape; focus not returned
Screen reader	Unnamed dialog; no real role/state; background content still reachable
Visual	z-index wars; page scrolls behind; backdrop/layering breaks
Data	Destructive actions without confirmation; stale returnValue; nested modals break focus
Business	Accessibility debt; every custom modal must be maintained and re-tested
Where it fails — failure taxonomy
- Authoring: custom modal; show() for modal; open for modal; no aria-labelledby; no close button; unlabeled icon; autofocus Delete; no description.
- CSS/JS: cancel prevented forever; focus not returned; body scrolls; stale returnValue; showModal() on open dialog; nested modals; backdrop click destructive; animation without allow-discrete.
- AT/browser: unnamed dialog; div with role=dialog but no behaviour; aria-modal on non-modal div; iOS scroll quirks; inconsistent focus return.
Rules that must hold
- Modal: showModal(); non-modal: show() / open; do not confuse them.
- Name: aria-labelledby the heading or aria-label; description: aria-describedby.
- Destructive confirmations: focus Cancel; name the count/consequence.
- Reset returnValue before opening.
- Restore focus to the opener on close; fall back to a logical element if it is gone.
- Lock background scroll if needed; use scrollbar-gutter: stable to avoid layout shift.
- Backdrop click is not native; add deliberately and avoid it for destructive actions.
- role="alertdialog" for urgent confirmations; popover is not a dialog replacement.
Example
<dialog id="confirm-delete"
        aria-labelledby="confirm-title"
        aria-describedby="confirm-desc">
  <h2 id="confirm-title">Delete 3 invoices?</h2>
  <p id="confirm-desc">This cannot be undone.</p>
  <form method="dialog">
    <button value="cancel" autofocus>Cancel</button>
    <button value="delete">Delete 3 invoices</button>
  </form>
</dialog>
const dialog = document.querySelector("#confirm-delete");
const opener = document.querySelector("#delete-selected");

opener.addEventListener("click", () => {
  dialog.returnValue = "";
  dialog.showModal();
});

dialog.addEventListener("close", () => {
  if (dialog.returnValue === "delete") {
    // perform deletion
  }
  opener.focus();
});
Verification
Tab/Shift+Tab stay inside; Escape closes; focus returns; name and description announced; background inert; body does not scroll; close button named; Cancel receives focus; nested dialogs behave.
7. HTML.05.07 — Row actions and bulk select [P1]
Definition. Row actions are persistent, labeled, row-contextual, touch-sized controls; bulk selection uses labeled checkboxes, an indeterminate select-all, an announced count, and an accessible destructive confirmation.

What it is — mechanics
Selection is state. Native checkboxes expose checked and indeterminate; AT announces “mixed” for partial selection. Select-all is a tri-state control. The bulk bar is a conditional region; the count is a live status. Actions are controls with names; destructive actions need an accessible confirmation.
- Row actions — edit, delete, duplicate, view, download, assign. Use real <button>s or <a>s.
- Persistent action column — visible on hover, focus, and touch.
- Accessible names — icon-only buttons need aria-label="Edit invoice INV-123"; the icon is aria-hidden="true".
- Touch targets — WCAG 2.5.8 AA: at least 24×24 CSS px; 44×44 preferred.
- Bulk select — labeled per-row checkbox; header “Select all” with indeterminate state.
- Count + bulk bar — “3 of 20 selected” in role="status"; bulk actions appear when selection > 0; do not steal focus.
- Scope — current page vs all filtered results; label explicitly.
- Destructive confirmation — <dialog> / role="alertdialog" naming count/items, consequences, focus Cancel, return focus.
- Forms — name / value; real submission; CSRF protection; server-side validation.
- indeterminate is a property, not an attribute; it maps to “mixed” but does not change form submission by itself.
- Tri-state select-all: checked when all, indeterminate when some, unchecked when none; zero rows must be unchecked and not indeterminate.
- Select-all scope: current page vs all filtered results; selection may persist across pagination.
- Count in role="status"; update text, do not recreate the region.
- Bulk bar must not steal focus; if it hides while focus is inside, move focus first.
- Disabled: disabled removes from tab order; aria-disabled keeps focusable but requires preventing activation and explaining why.
Why we use it
- Tables are workspaces; users edit, delete, export, assign, and moderate in bulk.
- Persistent, labeled actions work for keyboard, touch, screen reader, and voice.
- Tri-state selection and a live count prevent mistakes.
- Confirmation prevents destructive data loss.
- WCAG 2.1.1, 2.4.3, 2.5.8, 3.3.4, 4.1.2, 4.1.3.
Where we use it
Admin dashboards, CMS, CRM, order/invoice lists, user management, inventory, email clients, moderation queues, and any table with per-row operations.
If we don’t use it — what happens
Layer	Consequence
Touch / keyboard	Hover-only actions unreachable; tiny targets cause mis-taps
Screen reader	“Button” with no name; “checkbox” with no row context; silent count; missing mixed state
Visual	Users cannot tell all/some/none selected; bulk bar appears/disappears unpredictably
Focus	Bar hides while focused; focus lost after deletion
Data	Wrong scope deletes too much; no confirmation; partial bulk failure unreported
Business	Support tickets; data loss; failed audits; eroded trust
Where it fails — failure taxonomy
- Authoring: hover-only; unlabeled icons; unlabeled checkboxes; missing action header; tooltip-only names; duplicate “Edit”; clickable <tr>.
- CSS: tiny targets; hover on touch; focus indicator removed; actions hidden on narrow screens.
- JS/state: zero-row select-all; no indeterminate; count silent; bar hides focus; no confirmation; wrong scope; selection lost; hard-coded count; aria-selected misuse; no server validation/CSRF; partial failure unreported; focus lost after delete.
- AT/browser: no row context; mixed not exposed; live region silent; disabled unexplained; target size failure.
Rules that must hold
- Real <button> / <a>; no clickable div/tr without keyboard support.
- Icon aria-hidden="true"; button aria-label includes row context.
- Persistent actions: visible on hover, :focus-within, and touch (@media (hover: none)).
- Target size ≥24×24 CSS px (AA); 44×44 preferred.
- Per-row checkbox label includes the row identifier; header checkbox label states scope.
- selectAll.checked = rows.length > 0 && checked === rows.length;
- selectAll.indeterminate = checked > 0 && checked < rows.length;
- Count in role="status"; bulk bar does not steal focus; if it hides while focused, move focus first.
- Destructive confirmation: dialog names count/items, explains consequences, focuses Cancel, returns focus.
- Forms submit real name / value; CSRF; server-side authorization and validation.
Example
<th scope="col">
  <input type="checkbox" id="select-all"
         aria-label="Select all invoices on this page">
</th>
…
<input type="checkbox" name="ids" value="INV-123"
       aria-label="Select invoice INV-123">
…
<p id="selection-status" role="status"></p>

<div id="bulk-bar" role="region" aria-label="Bulk actions" hidden>
  <button type="button">Delete selected</button>
</div>
const selectAll = document.querySelector("#select-all");
const rowChecks = [...document.querySelectorAll('tbody input[name="ids"]')];
const bulkBar = document.querySelector("#bulk-bar");
const status = document.querySelector("#selection-status");

function syncSelection() {
  const checked = rowChecks.filter(c => c.checked).length;

  selectAll.checked = rowChecks.length > 0 && checked === rowChecks.length;
  selectAll.indeterminate = checked > 0 && checked < rowChecks.length;
  bulkBar.hidden = checked === 0;
  status.textContent = `${checked} of ${rowChecks.length} selected`;
}

rowChecks.forEach(c => c.addEventListener("change", syncSelection));
selectAll.addEventListener("change", () => {
  rowChecks.forEach(c => { c.checked = selectAll.checked; });
  syncSelection();
});
Verification
Keyboard-only selection and bulk actions; SR announces count and checkbox states; select-all shows mixed; count correct after pagination/filtering; destructive action opens an accessible dialog and returns focus; touch targets measured; actions reachable on touch.
8. HTML.05.08 — Lists and description lists [P1]
Definition. Lists encode sequences and hierarchies with ul / ol / li; dl / dt / dd encode term–description pairs; list semantics survive visual restyling.

What it is — mechanics
A list is a container plus items. AT announces “list, N items” and exposes hierarchy. <ol> carries ordinal semantics; start, reversed, type, and <li value> change the semantic numbering. <dl> carries term–description pairs. CSS markers and counters are visual; they do not replace list semantics.
- <ul> — unordered list; <ol> — ordered list; <li> — item.
- <menu> — also a list container (list of commands); rarely used, not a navigation-menu replacement.
- <dl> — description list; <dt> term, <dd> description; one term can have multiple descriptions; <div> wrappers may group pairs.
- Nested lists go inside an <li>, never as a sibling of <li>.
- <ol> attributes: start, reversed, type (1, a, A, i, I); <li value> overrides an item’s number.
- list-style: none can remove list semantics in Safari/VoiceOver; add role="list" to restore them; test the current browser.
- display:flex / display:grid on a list can affect semantics in some browsers; test.
- Hidden items (display:none) are not counted by AT.
- <menu> is a list of commands, not a navigation-menu replacement.
Why we use it
- AT announces item count and hierarchy.
- Users can navigate or skip lists.
- <ol> conveys order, not just visual numbering.
- <dl> expresses term–description relationships that a two-column layout does not.
- Native semantics are free and robust; CSS styling does not replace them.
- WCAG 1.3.1.
Where we use it
Navigation menus, breadcrumbs, steps, feature lists, search results, comments, glossaries, metadata, changelogs, related links, tag lists, and any sequence or hierarchy.
If we don’t use it — what happens
Layer	Consequence
Screen reader	Div/br “lists” read as one paragraph; no item count; no list navigation
Visual	Page may look like a list while semantics are gone
Order	<ol> semantics lost; CSS counters can diverge from real order
Definitions	<dl> used for layout misrepresents term/description relationships
Safari/VoiceOver	"list-style:none can drop list semantics without role=""list"""
Business	Navigation and search results become harder to scan and operate
Where it fails — failure taxonomy
- Authoring: fake lists; layout lists; missing role="list"; dl misuse; li outside list; nested sibling; ul for tabs/menus.
- CSS: display:none changes count; CSS counters diverge; flex/grid on ul; markers removed without semantics.
- JS/state: dynamic items without list structure; visual numbering overriding semantics; selection not reflected.
- AT/browser: Safari/VoiceOver loses semantics; no role="list"; plain list used as menu.
Rules that must hold
- <ul> / <ol> contain <li>; nest inside <li>.
- <ol> uses start, reversed, type, <li value> for semantic numbering.
- <dl> uses <dt> / <dd>; one term may have multiple descriptions; <div> grouping is allowed.
- Add role="list" when markers are removed if Safari/VoiceOver loses semantics; test.
- Do not use lists for layout; use CSS Grid/Flexbox.
- <menu> is a list of commands, not a navigation-menu replacement.
Example
<ul>
  <li>Invoices</li>
  <li>Customers</li>
</ul>

<ol start="3" reversed>
  <li>Verify payment</li>
  <li>Pack order</li>
</ol>

<dl>
  <dt>Invoice total</dt>
  <dd>$1,250.00</dd>
  <dt>Due date</dt>
  <dd>15 January 2026</dd>
</dl>
<ul class="nav-list" role="list">…</ul>
Verification
SR announces list and item count; list-style:none still exposes semantics with role="list"; nesting is valid; hidden items are not counted; test Safari/VoiceOver.
9. HTML.05.09 — details/summary disclosure [P2]
Definition. <details> with <summary> is a native disclosure: the summary toggles content, the browser exposes expanded/collapsed state, and keyboard activation works without JavaScript.

What it is — mechanics
<details> is a native disclosure. <summary> is the toggle and should be the first child; if absent, the browser supplies a default label. open controls state; toggle fires on change; name creates exclusive accordions in current browsers. Closed content is not rendered, focused, or exposed.
- <summary> — first child; short, descriptive visible label.
- open — initial/current state; toggle fires on change.
- name — exclusive accordion group; progressive enhancement; feature-detect.
- Keyboard — Enter/Space toggles; <summary> is focusable; browser exposes expanded/collapsed.
- Hidden content is not focusable or exposed until opened.
- Do not put interactive controls inside <summary>.
- Use for FAQs, advanced settings, disclosures — not primary navigation.
- Headings inside <summary> are allowed; test document structure.
- Styling: summary::marker; removing the marker may reduce affordance; test semantics.
- Find-in-page may auto-open details in some browsers; behaviour varies.
- Print: closed content may not print; use open or print CSS.
- ::details-content and content-visibility are emerging styling hooks; progressive.
Why we use it
- Native keyboard activation and expanded/collapsed state.
- No JavaScript means fewer custom bugs.
- Progressive disclosure reduces cognitive load.
- Hidden content leaves the focus order.
- Exclusive accordions via name where supported.
- WCAG 4.1.2, 2.1.1.
Where we use it
FAQs, help sections, advanced filters/settings, privacy explanations, progressive disclosure, long forms, shipping/returns, changelogs, onboarding.
If we don’t use it — what happens
Layer	Consequence
Keyboard	Div toggle unreachable; no expanded state; wrong focus order
Screen reader	No role/state; users cannot tell open from closed; hidden content may remain tabbable or be exposed incorrectly
Visual	Custom markers/affordances inconsistent; animation may ignore reduced motion
State	App state desyncs from open; exclusive accordion behavior raced
Business	Accessibility debt; custom accordion bugs; more code to maintain
Where it fails — failure taxonomy
- Authoring: div toggle; interactive content in <summary>; missing summary; summary not first; vague/long summary.
- CSS: forcing closed content visible; marker removal without affordance; animation ignoring reduced motion; print hiding content.
- JS/state: assuming name; app state desync; toggling open without toggle; nested details.
- AT/browser: name unsupported; find-in-page variance; closed content exposure differences.
Rules that must hold
- <summary> first; keep it short and descriptive.
- Do not put buttons/links inside <summary>; if unavoidable, test click and key behaviour.
- Sync open with app state; listen to toggle.
- Use name as progressive enhancement; feature-detect.
- Do not use <details> for primary navigation or content that must always be reachable.
- Test print and find-in-page behaviour.
Example
<details>
  <summary>Shipping and returns</summary>
  <p>Orders ship within 2 business days. Returns are accepted for 30 days.</p>
</details>

<details open>
  <summary>Billing address</summary>
  <p>…</p>
</details>

<details name="faq">
  <summary>Can I change my order?</summary>
  <p>Yes, within one hour of placing it.</p>
</details>
Verification
Enter/Space toggles; SR announces expanded/collapsed; open is correct; closed content is not focusable; exclusive name only where supported; print output is intentional.
Composite architecture — a §5-compliant table
State machine
idle → loading → success(full | empty | partial) → error, with selection and dialog state layered on top.
DOM order
1. Wrapper: role="region", aria-label, tabindex="0".
2. <table>: <caption> first; <thead> / <tbody>; <th scope>; numeric classes.
3. Status region: role="status" outside the table.
4. Bulk bar: role="region", hidden when no selection.
5. Dialog: aria-labelledby / aria-describedby, form method="dialog".
Contracts
- Semantic: native table/list/disclosure/dialog; no fake elements.
- Relationship: caption/scope/headers; label/control; name/surface.
- State: aria-busy, indeterminate, open, returnValue.
- Interaction: focus containment, focus return, focus-safe bulk bar, keyboard scroll.
Data flow
request → validate → normalize → render → announce → focus management.

On failure: preserve filters, show error + retry, announce, keep focus.
Non-negotiable checks
- Every interactive control has a name and a visible focus state.
- Every state change that matters is announced once.
- Every hidden thing has a reveal path or is intentionally removed.
- Every modal returns focus.
- Every table survives 320px, 400% zoom, RTL, touch, and screen reader.
Interaction contract
User action	Required result
Tab into table	Reaches the named scroll region, then controls inside
Arrow keys in scroll region	Scroll horizontally without moving the page
Screen reader enters table	Announces caption, dimensions, headers
Filter returns nothing	Empty row with cause + action; status announced
Loading starts	"aria-busy=""true""; skeletons hidden; “Loading…” announced"
Row selected	Count announced; select-all becomes mixed
Select all clicked	All visible rows selected; scope label matches behaviour
Bulk bar appears	Focus stays where it was
Bulk bar hides while focused	Focus moves to select-all/heading first
Delete clicked	Accessible dialog names count; Cancel focused; focus returns
Dialog closed with Escape	Focus returns to opener; returnValue is correct
Testing matrix
Test	What it catches
Keyboard only	Missing focusability, traps, hidden actions, focus return
Screen reader (NVDA/JAWS/VoiceOver)	Missing names, wrong headers, silent states, fake skeletons
320px / 400% zoom	Clipping, page overflow, unreachable columns
RTL	Sticky side, alignment, bidi numbers
Touch device	Hover-only actions, target size, sticky hover
Reduced motion	Skeleton shimmer, dialog animation
Network throttling/failure	Loading, empty, error, retry, aria-busy
Pagination/filtering	Count, select-all scope, stale state
Print	Sticky/overflow, closed details, repeated headers
AX tree inspection	display changes stripping table/list semantics
Automated (axe/Playwright)	Missing names/roles/attributes — not a substitute for manual
Screen-reader checks worth running
- Navigate a simple table; confirm caption and header per cell.
- Navigate a rowspan / colspan table; confirm explicit headers / id.
- Enter a scroll region with Tab; confirm arrows scroll and focus ring is visible.
- Trigger loading, empty, and error; confirm one announcement per transition.
- Toggle a checkbox and select-all; confirm “checked”, “unchecked”, and “mixed”.
- Open a dialog; confirm name, description, focus containment, Escape, and focus return.
- Toggle a disclosure; confirm expanded/collapsed state.
- Remove list markers; confirm list count in Safari/VoiceOver.
Future platform (progressive, feature-detect)
Feature	Relevance
closedby + requestClose()	Native dialog light dismiss / close requests
popover	Non-modal menus/tooltips; not a dialog replacement
commandfor / command	Declarative dialog/control invocation
::details-content	Styling disclosure content
Container queries / :has()	Responsive table/card decisions
scrollbar-gutter	Stable layout with scroll locks
Intl.NumberFormat	Locale-correct numeric display
ARIA grid virtualization	aria-rowcount / colcount, row/col indices
:focus-visible / :focus-within	Keyboard-visible actions and focus-safe containers
Future-proofing rules
- Use native elements first; add platform features as enhancement.
- Feature-detect attributes and methods; never require them for correctness.
- Keep the accessible name, state, and relationship in HTML, not only in JavaScript.
- Treat visual styling as a layer over semantics, not a replacement.
Bottom line
- Depth means contracts, not decoration. Every §5 concept maps a visual convention to a programmatic contract; the failure is always a broken contract, not a missing style.
- The highest-risk mechanics are header assignment, grid keyboard mode, scroll-region focus, live-region timing, dialog focus return, checkbox mixed state, and disclosure state.
- Verification is part of the definition. If a pattern cannot be tested with keyboard, screen reader, zoom, RTL, touch, and network failure, it is not complete.
- The section is now structurally complete: 9 concepts, including lists and <details>, with the dialog-naming error corrected and colspan fixed.
- No web was used. All content is internal knowledge, checked for precision and edge cases.