§3 · Forms & input types — Concept-by-concept detailed explanation
Source: 02-html-semantics.md — §3 (concepts HTML.03.01–`HTML.03.10`, bullets at lines 550–559, HTML.03.01 deep note lines 563–1070). Each concept covers: detailed explanation, why we use it, where we use it, why this syntax / what happens if not used, current & future technology fit, mistakes found in the shared file, the correct definition/sentence, and a current HTML example.

Mistakes first — what was wrong in the shared file's §3
No factual errors found in §3. One minor redundancy (optional polish — not applied to the shared file):
Line	Concept	Issue	Better wording
557 (HTML.03.08)	Required vs optional	Says required + aria-required — native required already exposes the required state to assistive tech; adding aria-required on a native control is redundant (first rule of ARIA: don't add ARIA when native HTML does the job)	"""required (native already exposes the required state; aria-required only for custom ARIA controls)"""
Everything else — the 10 bullets and the entire HTML.03.01 deep note — is accurate for current browsers and standards.
1. HTML.03.01 — label association [P0]
Detailed explanation
<label> is the native HTML element that gives a labelable form control its accessible name and forwards pointer activation to it. It is not a caption that happens to sit nearby — it is a programmatic relationship with three effects:
1. The browser computes the control's accessible name from the label's text.
2. Clicking or tapping the label focuses or activates the control (bigger hit target).
3. The label/control relationship is exposed to assistive technology (UIA LabeledBy; IAccessible2/ATK labelled-by relations).
Labelable elements only: button, input (except type="hidden"), meter, output, progress, select, textarea, and form-associated custom elements (static formAssociated = true + attachInternals()). A <div role="textbox">, an <a>, or an autonomous custom element is not labelable — for does nothing; use aria-labelledby / aria-label / ElementInternals.

Two association forms:
- Explicit — <label for="email">Work email</label><input id="email">. for takes a single, case-sensitive ID (not a list, not #email, not a URL fragment). Duplicate IDs → first match wins (classic repeated-component bug). for="" finds no control and does not fall back to wrapping.
- Implicit (wrapping) — <label>Work email <input id="email"></label>: the first labelable descendant becomes the control. A <button> placed before the input inside the label would become the control (invalid content model).
- Combined — for pointing at the nested control is legal and gives maximum compatibility.
- Multiple labels for one control concatenate their text in tree order; label and control must be in the same DOM tree (no crossing shadow roots or iframes).
- DOM API: input.labels (NodeList), label.control, label.form, label.htmlFor.
What contributes to the name: the label's full text alternative — nested markup text, image alt, SVG <title>, CSS ::before/`::after`; helper text inside the label joins the name (keep hints in aria-describedby instead); a link inside a label stays clickable (activation is suppressed for interactive descendants) but its text also joins the name — put links outside the label. Headings and extra labelable descendants violate the label's phrasing-content content model. Buttons and button-like inputs are labelable but should get their text from content/`value`/`alt`, not <label>.

Accessible-name precedence for text-like inputs (HTML-AAM):
aria-labelledby > aria-label > <label> > title > placeholder > aria-placeholder > no name.
- placeholder, title, and aria-placeholder are last-resort fallbacks — inconsistent, non-persistent; placeholder disappears on typing and is explicitly not a label.
- aria-label overrides the visible label; if the visible text isn't contained in the name, WCAG 2.5.3 Label in Name fails (breaks voice control like "Click Work email").
- A label must stay in the accessibility tree: clip/clip-path visually-hidden keeps the name; opacity: 0 keeps it but wastes layout; display: none, visibility: hidden, and aria-hidden="true" remove it → no name.
- An empty label can suppress the title/`placeholder` fallback (current Chromium) — don't rely on fallbacks to rescue a broken label.
- Exact fallback ordering among title/`placeholder`/`aria-placeholder` is engine-sensitive; treat it as guidance, never as a reason to skip a real label.
Activation and edge cases: clicking a label focuses text inputs, toggles checkboxes/radios, opens the file picker, focuses/opens selects. Don't attach click handlers to both label and control (double-fire) — listen to change on the input. Never hide the control with display: none / aria-hidden (loses keyboard focus); clip-based hiding keeps it focusable — move the focus ring to the custom visual with input:focus-visible + .box. <output>'s own for lists contributing controls — it is not a label association. <legend> names the group, not each radio.

Modern/emerging tech: Element.ariaLabelledByElements / ElementInternals.ariaLabelledByElements (element-reference ARIA, Baseline 2025 — feature-detect); form-associated custom elements work, but as of December 2026 Safari/VoiceOver still doesn't expose the attached label as the name (WebKit bug 259124) — set internals.ariaLabel mirroring the visible label as fallback; customizable <select> (appearance: base-select, <selectedcontent>) — label the <select>, not its select button; :user-invalid/`:user-valid` for validation styling; React 19 forms/actions; React useId() for stable unique IDs.

Why we use it
It is the difference between "Edit text, blank" and "Work email, edit text, required" — the user knows what to type. Also: enlarged click/tap targets for motor-impaired users, persistent labels for cognitive users, visible text matching voice commands, better autofill/password-manager recognition, stable test selectors (getByLabel("Work email")). WCAG 1.3.1 (A), 2.4.6 (AA), 2.5.3 (A), 3.3.2 (A), 4.1.2 (A), 2.5.8 (AA), 1.4.3 (AA). Legal: WCAG 2.2 AA common target, EAA (June 2025), ADA Title II (WCAG 2.1 AA).

Where we use it
Every form control in every form: signup/login, checkout, settings, search, newsletter, contact, profile. Text inputs above the control; checkbox/radio labels to the right; design-system contract makes label a required prop, hint → aria-describedby, error → visible + aria-describedby + aria-invalid="true", id from useId. Custom controls → ARIA naming or ElementInternals, never label for on a div.

Why this syntax / if not used
- Native <label> vs placeholder/`aria-label`/`title`/`aria-labelledby`: placeholder disappears and has low contrast; aria-label is invisible and overrides visible text (breaks 2.5.3); title is tooltip-only; aria-labelledby adds no click target; aria-describedby is a description, not a name. Native <label> is persistent, visible, clickable, and free of ARIA.
- for + id is predictable and separates layout; wrapping needs no ID and enlarges checkbox/radio targets; combined gives maximum compatibility.
- If omitted/mismatched: "Edit text, blank"; visible label not announced; duplicate IDs in repeated components point at the first field; label hidden with display: none/`aria-hidden` silently loses the name; helper text inside label bloats the name; placeholder-as-label vanishes on typing; axe rules label, label-title-only and Lighthouse's "Form elements do not have associated labels" fail.
Correct definition / sentence
Label association is the programmatic link — via <label for> matching a control's id, or by wrapping the control — that gives a form control its accessible name and turns the whole label into a bigger click/tap target. It is not a placeholder, not a hint, not a validation rule, and not the submitted value.

Example (current HTML)
<div class="field">
  <label for="email">Work email</label>
  <input
    id="email"
    name="email"
    type="email"
    autocomplete="email"
    required
    aria-describedby="email-help"
  >
  <p id="email-help">We will only use this for receipts.</p>
</div>

<label class="check">
  <input type="checkbox" name="newsletter">
  <span>Send me product news</span>
</label>

<fieldset>
  <legend>Delivery speed</legend>
  <label><input type="radio" name="speed" value="standard" checked> Standard — 3–5 days</label>
  <label><input type="radio" name="speed" value="express"> Express — next day</label>
</fieldset>
// React: SSR-stable unique ID
const id = useId();
<label htmlFor={id}>Work email</label>
<input id={id} name="email" type="email" />
Verify: input.labels, DevTools → Accessibility pane → Name = label text, Description = hint, Role = native role.

Mistakes found in the shared file
- None in this concept — the deep note is accurate.
2. HTML.03.02 — Input type selection [P0]
Detailed explanation
The type attribute chooses the input's UI, value format, built-in validation, semantics/role, and — most importantly on phones — the virtual keyboard:
- text — default; general single-line text.
- email — validates email syntax (supports multiple), mobile keyboard with @; does not verify the mailbox exists.
- tel — no built-in format validation (international formats vary), phone keypad; pair with autocomplete="tel" and a pattern if needed. Never type="number" for phone numbers.
- url — requires a valid absolute URL (with scheme), URL-friendly keyboard.
- number — spinner UI, min/`max`/`step` validation, valueAsNumber. Unsuitable for credit cards, OTPs, phone/postal codes (values are treated numerically: leading zeros are not reliably preserved — they may normalize on stepping or via valueAsNumber, maxlength is ignored, long digit strings lose precision, scroll wheel can change values).
- date, time, datetime-local, month, week — native pickers, localized display, ISO values; clear UI varies by browser.
- search — search semantics (role searchbox); some mobile keyboards show a Search key.
- password — masks input; pair with autocomplete="current-password" / "new-password".
- Others: checkbox, radio, file (+ accept, multiple), range, color, hidden, submit, reset, button, image.
  An unknown type value falls back to text. Role mapping: number → spinbutton, search → searchbox, others → textbox. Complements: inputmode (keyboard hint), autocomplete (purpose), enterkeyhint (label of the virtual Enter key — go, next, done, search, send), and showPicker() (newer programmatic picker opener for date/color/file/select, needs user activation).
Why we use it
Right keyboard = faster, fewer errors on mobile (numeric keypad for quantities, @ key for email, phone pad for tel, slash key for URLs); free native validation; correct role announced by screen readers; native date pickers; password masking; proper autofill matching.

Where we use it
Every <input> in every form: registration/login (email, password), checkout contact (tel, email), address (text + autocomplete), quantities (number), dates (date), search bars (search), file uploads (file + accept), payment (use text + inputmode="numeric" + autocomplete="cc-number", not number).

Why this syntax / if not used
- Declarative, no JS, works even if scripts fail; email/`tel`/`url` produce both the right keyboard and validation; type="text" + JS regex gives no email keyboard and no native validation.
- type="number" is the wrong tool for identifiers/OTP/cards: type="text" inputmode="numeric" gives the keypad without stripping/normalizing zeros or adding spin buttons.
- If missing/misused: default text → full QWERTY for OTP/quantity/phone; no format validation; type="number" rejects + for phones and normalizes leading zeros; maxlength doesn't constrain number; no password → password visible and password managers confused; no date → ambiguous typed formats; screen readers announce generic "text field" instead of searchbox/spinbutton.
Modern & future tech fit
Mobile OSes/autofill engines map type + autocomplete to keyboards and suggestions; showPicker() gives custom trigger buttons native pickers; VirtualKeyboard API (navigator.virtualKeyboard.overlaysContent, env(keyboard-inset-height)) is emerging in Chromium-based browsers; inputmode remains the interoperable baseline. AI agents/automation read control roles/types (spinbutton, searchbox, date) and constraint states.

Mistakes found in the shared file
- None — accurate. Optional nuance: number is not for cards/OTP/phone/postal codes.
Correct definition / sentence
Input type selection means choosing the type attribute (email, tel, url, number, date, search, password, …) that matches the data so mobile browsers show the right keyboard, native validation runs, and assistive tech announces the correct role.

Example (current HTML)
<label for="email">Email</label>
<input id="email" name="email" type="email" autocomplete="email">

<label for="phone">Phone</label>
<input id="phone" name="phone" type="tel" autocomplete="tel">

<label for="website">Website</label>
<input id="website" name="website" type="url">

<label for="qty">Quantity</label>
<input id="qty" name="qty" type="number" min="1" max="99" value="1">

<label for="delivery">Delivery date</label>
<input id="delivery" name="delivery" type="date">

<label for="search">Search</label>
<input id="search" name="q" type="search">

<label for="password">Password</label>
<input id="password" name="password" type="password" autocomplete="current-password">

<!-- Bad: number for a card number / OTP / phone / postal code -->
<input id="card" name="card" type="number">
3. HTML.03.03 — autocomplete tokens [P1]
Detailed explanation
autocomplete tells browsers, password managers, and assistive tech the semantic purpose of a field so they can autofill or offer to save values. Values are space-separated: optional section-* prefix, optional shipping/`billing`, optional contact qualifier (home/`work`/`mobile`/`fax`/`pager`), then the field token — e.g. billing street-address, shipping postal-code, home tel.
Common tokens:
- Identity: name, given-name, family-name, username, email, tel, organization
- Address: street-address, address-line1/`2`/`3`, address-level1/`2`, postal-code, country/`country-name`
- Passwords/OTP: current-password, new-password, one-time-code
- Payment: cc-name, cc-number, cc-exp, cc-exp-month, cc-exp-year, cc-csc
- Dates: bday, bday-day/`month`/`year`
- Special: on/`off` (off does not reliably disable password managers). Invalid tokens are ignored.
- Modern: autocomplete="username webauthn" enables passkey/WebAuthn conditional UI autofill suggestions in supporting browsers (fallback still works).
Why we use it
Users don't retype long addresses and card numbers on mobile; password managers fill and save correctly; new-password prevents wrong autofill on registration and current-password enables saving on login; one-time-code lets mobile OSes suggest SMS codes; fewer typos and lower abandonment.

Where we use it
Sign-up (username, new-password), login (username, current-password; username webauthn for passkey autofill), password reset/change, OTP (one-time-code), checkout shipping/billing address tokens, payment (cc-*), profile/settings (name, email, tel), contact forms.

Why this syntax / if not used
- Standardized tokens are understood by browser autofill, OS password managers, and third-party password managers with no JS; heuristics from name/`placeholder`/label are fragile and custom JS autofill is insecure.
- autocomplete="off" is not a security/privacy control and is often ignored for password fields — correct tokens are the fix.
- section-* + shipping/`billing` disambiguates repeated tokens (two addresses); plain duplicates are ambiguous.
- If missing/misused: users manually type addresses/card numbers (typos, abandonment); password managers fail to save/fill or fill the login password into a registration field; SMS OTP copied by hand; autofill lands in the wrong field.
Modern & future tech fit
Passkeys/WebAuthn conditional UI (autocomplete="username webauthn" on the username field in a real form); OS autofill (one-time-code, email, tel, postal-code); payment autofill (cc-* tokens, not type="number"); password managers rely on username + current-password/`new-password` and a real <form> + submit button; AI browser agents use autocomplete tokens as an extra field-purpose signal.

Mistakes found in the shared file
- None — all listed tokens are valid.
Correct definition / sentence
Autocomplete tokens are standardized autocomplete attribute values (name, email, tel, street-address, cc-number, one-time-code, current-password, …) that tell the browser what each field is for so it can autofill values and let password managers save them.

Example (current HTML)
<label for="username">Username</label>
<input id="username" name="username" autocomplete="username webauthn">

<label for="new-password">New password</label>
<input id="new-password" name="new-password" type="password"
       autocomplete="new-password">

<label for="otp">Verification code</label>
<input id="otp" name="otp" type="text" inputmode="numeric"
       autocomplete="one-time-code" maxlength="6">

<label for="cc-number">Card number</label>
<input id="cc-number" name="cc-number" inputmode="numeric"
       autocomplete="cc-number">

<!-- Bad: no tokens, or autocomplete=off on login -->
<form autocomplete="off">…</form>
4. HTML.03.04 — inputmode [P1]
Detailed explanation
inputmode is a hint for the on-screen keyboard layout. It changes no validation, no value sanitization, and no role — it only asks the OS for a keyboard type: none, text, tel, url, email, numeric, decimal, search. Meaningful on <input>, <textarea>, and contenteditable elements. enterkeyhint complements it by labeling the Enter key (go, next, done, search, send, previous, enter).
Use it when type would add unwanted behaviour: OTP/6-digit code → type="text" + inputmode="numeric" + autocomplete="one-time-code" + maxlength="6"; money → type="text" + inputmode="decimal" (shows the locale decimal separator); ZIP/postal code → type="text" + inputmode="numeric".

Why we use it
Users get the right keyboard (numeric keypad for OTP, decimal keypad for prices) without sacrificing the validation/format behavior of type="text" and without the quirks of type="number". Faster entry, fewer mistakes on mobile.

Where we use it
OTP/PIN fields, prices/money inputs, quantities, phone fields, postal codes, URL/email fields, search fields, contenteditable widgets; pair with enterkeyhint="search"/`"done"/"next"` for keyboard flow.

Why this syntax / if not used
- type="number" gives a number pad but adds spinner, changes validation, and treats values numerically — wrong for OTP/card/postal codes; type="text" alone gives full QWERTY.
- pattern="[0-9]*" was an old iOS numeric-keyboard hack; inputmode="numeric" is the modern cross-platform hint (can keep pattern for validation).
- decimal vs numeric: numeric typically shows digits only; decimal includes the locale decimal separator for money.
- inputmode is a hint, not validation — enforce format with pattern, maxlength, and server validation.
- If missing/misused: OTP/quantity/money fields show full QWERTY (slow, typos); numeric on a name/address field makes letters hard to type; trusting inputmode for validation lets letters through (paste/dictation).
Modern & future tech fit
Mobile-first/PWA forms rely on it; OS virtual keyboards honor it. Emerging VirtualKeyboard API (Chromium-based) lets PWAs set navigator.virtualKeyboard.overlaysContent = true and adapt layout with env(keyboard-inset-height); inputmode stays the portable baseline. enterkeyhint is part of the modern mobile form toolkit.

Mistakes found in the shared file
- None — accurate.
Correct definition / sentence
inputmode is a hint that tells mobile browsers which virtual keyboard to show (such as numeric, decimal, tel, email, url) without changing the input's validation or value behavior.

Example (current HTML)
<label for="otp">6-digit code</label>
<input id="otp" name="otp" type="text" inputmode="numeric"
       autocomplete="one-time-code" maxlength="6" pattern="[0-9]{6}"
       enterkeyhint="done">

<label for="price">Price</label>
<input id="price" name="price" type="text" inputmode="decimal">

<!-- Bad: OTP with no keyboard hint; numeric mode on a name field -->
<input id="otp2" name="otp2" type="text" maxlength="6">
<input id="fullname" name="fullname" inputmode="numeric">
5. HTML.03.05 — Native validation [P1]
Detailed explanation
HTML constraint validation gives free browser validation with no JavaScript:
- required — value must be present (for checkboxes: must be checked; for a radio group: required on any radio in the same name group makes the group required).
- minlength / maxlength — text-like controls and <textarea> (minlength applies to user-entered values only).
- min / max / step — numeric, range, and date/time types; step enforces increments (e.g. step="0.01" for money).
- pattern — anchored regular expression for text-like inputs (no need for ^…$); add a visible hint or title explaining the format.
- type — email and url add format constraints.
- Constraint Validation API: input.validity (flags valueMissing, typeMismatch, patternMismatch, tooLong, tooShort, rangeUnderflow, rangeOverflow, stepMismatch, badInput, customError, valid), input.validationMessage, input.willValidate, checkValidity(), reportValidity(), setCustomValidity(); on the form: form.checkValidity(), form.reportValidity().
- Behavior: an invalid form blocks submission and the browser shows a native bubble anchored to the first invalid field (unless novalidate/`formnovalidate`); invalid controls fire invalid events (non-bubbling — use capture on the form).
- Styling: :invalid matches immediately from first render (empty required fields look "wrong" before interaction) → prefer :user-invalid / :user-valid to style only after interaction.
- Security: client-side validation is UX only — always re-validate on the server.
Why we use it
Instant, accessible, zero-JS feedback; native bubbles are generally announced by screen readers; fewer server round trips; works with autofill; browser-localized validation messages; catches simple mistakes before a network round trip.

Where we use it
Every form — signup, login, checkout, address, settings, surveys, search filters — always paired with server-side validation and error wiring (HTML.03.07).

Why this syntax / if not used
- Declarative attributes work without JS and survive framework churn; required gives validation + exposed required state (no aria-required needed on native controls); pattern is anchored automatically but gives no explanation, so pair with a hint/`title`.
- setCustomValidity() integrates custom rules into the same native flow and validity state.
- Native attributes alone aren't enough for custom branding/localization/error summaries → combine with novalidate + custom UI, or call reportValidity() on demand.
- If not used/misused: invalid data reaches the server (late error or none); validation only after submit with no field marking → WCAG 3.3.1/3.3.3 failures; styling :invalid only turns every required field red on load; pattern with no hint leaves users guessing; relying on client validation alone is a security hole; minlength does nothing on type="number"; form-associated custom elements without ElementInternals.setValidity() don't participate.
Modern & future tech fit
:user-invalid / :user-valid are the modern validation-timing styles; Constraint Validation API + reportValidity() bridges to custom designs and design systems; form-associated custom elements participate via ElementInternals.setValidity(flags, message, anchor) (the anchor lets browsers anchor the message to the right inner element); form.requestSubmit() triggers validation + submit event properly (unlike legacy submit(), which skips both); AI agents/automation read validity/`validationMessage` and aria-invalid; server-side validation remains mandatory.

Mistakes found in the shared file
- None — accurate.
Correct definition / sentence
Native validation is the browser's built-in checking of form fields using HTML attributes such as required, minlength, pattern, and min/`max` (plus the Constraint Validation API), giving instant accessible feedback that must always be backed by server-side validation.

Example (current HTML)
<form action="/signup" method="post">
  <label for="email">Email</label>
  <input id="email" name="email" type="email" required>

  <label for="zip">ZIP code</label>
  <input id="zip" name="zip" inputmode="numeric" pattern="[0-9]{5}"
         title="5-digit ZIP code" required>

  <label for="qty">Quantity</label>
  <input id="qty" name="qty" type="number" min="1" max="10" step="1" required>

  <button type="submit">Create account</button>
</form>
/* Bad: styles untouched required fields on load */
input:invalid { border-color: red; }

/* Good: only after interaction/submission */
input:user-invalid { border-color: #b91c1c; }
input:user-valid { border-color: #15803d; }
// Custom rule integrated with native validation
if (["00000", "12345"].includes(zip.value)) {
  zip.setCustomValidity("Enter your real 5-digit ZIP code.");
} else {
  zip.setCustomValidity("");
}
6. HTML.03.06 — Fieldset and legend [P1]
Detailed explanation
<fieldset> groups related form controls; <legend> (first child) gives the group its accessible name. Assistive tech announces the group name when entering it, so a screen-reader user hears "Delivery speed, group" before the radios instead of ten radios with no question. Key rules:
- Each radio/checkbox still needs its own label — legend names the group, not the individual controls.
- <legend> must be the first child of <fieldset> to label it (spec wording: the fieldset's legend is its first legend element child).
- disabled on <fieldset> disables all descendant controls (except controls inside its first <legend>).
- No redundant role="group" needed — native fieldset maps to a group role.
- Can be nested (e.g. an address block inside "Shipping details").
- Style with CSS (border: 0; padding: 0; min-inline-size: 0;) without losing semantics.
- Form-associated custom elements inside a disabled fieldset receive formDisabledCallback(disabled).
Why we use it
Gives group context and a name; makes radio/checkbox groups intelligible; lets hints/errors apply to a group; supports bulk disabling. WCAG 1.3.1, 3.3.2.

Where we use it
Radio groups (payment method, delivery speed, plan), checkbox groups (interests, notifications), address blocks (billing vs shipping), personal-details sections, multi-step forms.

Why this syntax / if not used
- Native <fieldset> + <legend> gives group role, accessible name, disabled propagation, and form association for free; a <div> + heading or <p> above radios is just nearby text and not announced as a group name.
- role="group" / role="radiogroup" + aria-labelledby is the valid ARIA alternative for custom widgets, but native elements are simpler and more robust for native controls.
- A <fieldset> without <legend> is an unnamed group; a legend is not a substitute for individual labels.
- If not used/misused: screen reader reads ten radios ("radio button, not checked, 1 of 10") with no question; checkbox-set questions are lost; group errors can't be attached; manual per-control disabling misses controls and is error-prone; a legend not placed first may not name the fieldset.
Modern & future tech fit
Native group semantics are stable across all browsers/AT and navigable by AI agents/Playwright (getByRole("group", { name: "Delivery speed" })); fieldset disabled remains the standard for disabling sections and propagates to Web Components via formDisabledCallback; fieldset + legend inside <dialog>/`<form method="dialog">` works naturally; custom ARIA radiogroups still need roving-tabindex keyboard handling, which native radios get for free.

Mistakes found in the shared file
- None — accurate.
Correct definition / sentence
<fieldset> groups related form controls and <legend> gives that group a visible accessible name; use them for radio groups, checkbox sets, and related blocks — while still labeling each individual control.

Example (current HTML)
<fieldset class="field">
  <legend>Delivery speed</legend>

  <label>
    <input type="radio" name="speed" value="standard" checked>
    Standard — 3–5 days
  </label>

  <label>
    <input type="radio" name="speed" value="express">
    Express — next day
  </label>
</fieldset>

<!-- Disable a whole section -->
<fieldset disabled>
  <legend>Billing address</legend>
  <label for="bill-street">Street</label>
  <input id="bill-street" name="bill-street" autocomplete="billing street-address">
</fieldset>

<!-- Bad: no group, no legend -->
<p>Delivery speed</p>
<input type="radio" name="speed" value="standard"> Standard
<input type="radio" name="speed" value="express"> Express
7. HTML.03.07 — Error message wiring [P0]
Detailed explanation
Errors must be visible, programmatically associated, and announced:
- Visible text next to the field — never a red border or color alone (WCAG 1.4.1 Use of Color; use text + icon, with aria-hidden on decorative icons). Explain how to fix it: "Enter the 16 digits without spaces." (WCAG 3.3.3 Error Suggestion), not just "Invalid".
- Associate the message with aria-describedby="card-error" pointing at the message's id (space-separated IDs allowed — hint + error can both be referenced). The description is read after the name.
- Signal invalid state with aria-invalid="true" on the control when it fails validation; remove it when resolved.
- Announce dynamically: when an error is inserted after submit/AJAX, use role="alert" or an aria-live region that already exists in the DOM, and/or move focus to the first invalid field or error summary (tabindex="-1"). Without this, new text is silent.
- Error summary for long forms: a top-of-form block (role="alert") listing errors as links to fields, focused on submit — best practice.
- Do not put the error inside <label> — it would become part of the accessible name.
- aria-errormessage is a newer IDREF specifically for errors, exposed only when aria-invalid="true", support varies → prefer aria-describedby today.
- Client + server errors use the same wiring; preserve entered values and explain what to fix.
- WCAG 3.3.1 Error Identification (A), 3.3.3 Error Suggestion (AA), 1.3.1, 1.4.1, 4.1.2, 4.1.3 Status Messages (AA).
Why we use it
Screen-reader and color-blind users must know which field failed and why. A red border alone is invisible to assistive tech and easy to miss; proper wiring cuts failed submissions and support load.

Where we use it
Every validation surface: signup/login, checkout payment/address, OTP, settings, contact, filters; client-side validation and server-returned errors; async validation (username taken, invalid coupon).

Why this syntax / if not used
- aria-describedby is universally supported and attaches the visible message as the control's description (separate from the name); aria-invalid="true" gives the explicit invalid state — alone it doesn't announce the message.
- role="alert" implies aria-live="assertive" and aria-atomic="true" (don't add aria-live redundantly); it is good for one urgent error, can be noisy for many → use a summary or polite live region.
- aria-errormessage is semantically cleaner but only exposed when invalid and inconsistently supported → don't rely on it alone.
- Focus management matters because live-region announcements can be missed or interrupted; focusing the invalid field makes the screen reader read label + invalid + description.
- If not used/misused: red border only → screen-reader user hears nothing, resubmits, fails again; unassociated text isn't read on focus; error inserted with no live region/focus is silent for AT; error inside label pollutes the name; aria-invalid left true after fixing; aria-errormessage without aria-invalid exposes nothing; decorative error icon adds "image" noise; unsanitized server errors reflected into HTML → XSS.
Modern & future tech fit
WCAG 4.1.3 Status Messages makes live-region/focus feedback part of AA compliance; automation and AI agents read aria-invalid + descriptions; design systems/frameworks increasingly wire aria-describedby/`aria-invalid` automatically — verify generated DOM; form-associated custom elements can anchor validity messages via ElementInternals.setValidity(flags, message, anchor); aria-errormessage support may improve; aria-describedby remains interoperable.

Mistakes found in the shared file
- None — accurate.
Correct definition / sentence
Error message wiring means showing a visible, actionable error next to the field and connecting it programmatically with aria-describedby and aria-invalid="true" (announced via a live region or focus), rather than relying on a red border alone.

Example (current HTML)
<label for="card">Card number</label>
<input
  id="card"
  name="card"
  inputmode="numeric"
  autocomplete="cc-number"
  aria-invalid="true"
  aria-describedby="card-error"
>
<p id="card-error" class="error">Enter the 16 digits without spaces.</p>

<!-- role="alert" already implies aria-live="assertive" and aria-atomic="true" -->
<div id="form-status" role="alert"></div>
// Update error + state + announce
card.setAttribute("aria-invalid", "true");
card.setAttribute("aria-describedby", "card-error");
document.querySelector("#card-error").textContent =
  "Enter the 16 digits without spaces.";
const status = document.querySelector("#form-status");
status.textContent = ""; // reset, then set
requestAnimationFrame(() => {
  status.textContent =
    "There is 1 error. Card number: Enter the 16 digits without spaces.";
});
8. HTML.03.08 — Required vs optional [P1]
Detailed explanation
- Mark the minority state: if most fields are required, mark optional fields; if most are optional, mark required ones.
- Use the native required attribute — it exposes the required state to assistive tech automatically and triggers constraint validation. aria-required="true" is redundant on native controls (use it only on custom ARIA controls like div role="textbox").
- Give a visible cue plus text, not color alone: a legend/instruction before the form ("All fields are required unless marked optional") and/or visible "(optional)"/"(required)" text. If using *, explain it in the legend and keep the asterisk out of the spoken name where it adds noise (aria-hidden="true" on the star, or use text "required"/"optional" — either works if explained).
- For a radio group, required on a radio in the same name group makes the whole group required; pair with fieldset/`legend` (HTML.03.06).
- Don't mark fields required that aren't truly needed — it increases abandonment.
Why we use it
Users know upfront what they must fill in, reducing errors and abandonment; screen readers announce "required"; supports WCAG 3.3.2 Labels or Instructions (A), 3.3.1, 1.3.1.

Where we use it
Every form: signup, checkout, settings, surveys, contact, login; visible near labels/legends and explained before the form; referenced in the error summary.

Why this syntax / if not used
- Native required = validation + accessible state with one attribute, no JS/ARIA needed; aria-required adds nothing on native controls.
- "All fields required" legend beats starring every field (visual noise, meaningless for screen readers); an asterisk alone with no legend means nothing; color alone fails 1.4.1.
- "(optional)" in the label is read as part of the name — explicit and clear.
- If not used/misused: users hit errors after submit, don't know what was optional, abandon; screen readers announce a field as just "edit text" until error; every field starred with no legend → WCAG 3.3.2 failure; aria-required instead of required on a native input gives no native validation; required state shown only by color → color-blind/AT users miss it; required radio group with no fieldset/legend → required radios with no question.
Modern & future tech fit
Native required maps to the ARIA required state across browsers and AT; validation styling via :user-invalid; AI agents/voice control parse required state from the accessibility tree; custom controls must reflect required state via aria-required (or ElementInternals.ariaRequired), so ARIA reflection advances this in Web Components; framework form libraries rely on native required/`setCustomValidity` or expose aria-required for custom widgets.

Mistakes found in the shared file
- Line 557 minor redundancy: "required + aria-required" → native required alone is enough. (Optional fix, not applied.)
Correct definition / sentence
Required vs optional means clearly marking which fields must be completed using native required plus a visible, explained cue — preferably marking the minority state and explaining it before the form — rather than starring every field with no legend.

Example (current HTML)
<form action="/checkout" method="post">
  <p id="form-note">All fields are required unless marked optional.</p>

  <label for="email">Email</label>
  <input id="email" name="email" type="email" autocomplete="email"
         required aria-describedby="form-note">

  <label for="company">Company <span class="optional">(optional)</span></label>
  <input id="company" name="company" autocomplete="organization">

  <fieldset>
    <legend>Contact preference (required)</legend>
    <label><input type="radio" name="contact" value="email" required> Email</label>
    <label><input type="radio" name="contact" value="phone"> Phone</label>
  </fieldset>

  <button type="submit">Continue</button>
</form>

<!-- Bad: every field starred, no legend -->
<label for="name">Name *</label><input id="name" required>
<label for="phone">Phone *</label><input id="phone" required>
9. HTML.03.09 — Novalidate [P2]
Detailed explanation
novalidate is a boolean attribute on <form> that turns off the browser's automatic constraint-validation UI on submit — no native bubbles, and the form is allowed to submit even when controls fail constraints.
- It does not remove constraints or the API: form.checkValidity(), form.reportValidity(), input.validity, input.validationMessage, setCustomValidity(), and :invalid/`:user-invalid` all still work.
- Reflected as form.noValidate.
- Per-button alternative: formnovalidate on a submit button (e.g. "Save draft" skips validation while "Submit" validates).
- Typical pattern: form has novalidate; submit handler checks form.checkValidity(), shows custom accessible errors (HTML.03.07), focuses first invalid field; or calls reportValidity() when native UI is wanted.
- Only affects client-side submission checks — server validation remains mandatory.
Why we use it
It is required when using a custom validation UI/design system/localization/error summary: it prevents the native bubble from appearing alongside custom errors and gives control over presentation and announcements while still reusing the browser's constraint attributes and validity flags.

Where we use it
Design-system forms with custom error UI; multi-step checkout; localized error messages; accessible error-summary patterns; React Hook Form/Formik-style forms; server-action forms where the framework handles its own error flow.

Why this syntax / if not used
- Without novalidate, an invalid form never fires the submit event — the browser blocks it and shows its bubble first, so your custom validation code never runs on submit.
- formnovalidate on a specific submit button is the surgical version (Save draft vs Publish).
- e.preventDefault() inside submit does not replace novalidate for invalid forms (the event doesn't fire).
- Removing constraint attributes instead of using novalidate throws away the free validity API and :user-invalid.
- You can still call reportValidity() to show native UI on demand; form.noValidate = true for dynamic forms.
- If not used/misused: native bubble + custom error both appear; custom submit handler never runs for invalid forms; adding novalidate but implementing no client validation sends invalid data to the server (which must validate anyway); novalidate used to "skip validation" is a security/data-quality failure; custom error UI without aria-describedby/`aria-invalid`/live region is inaccessible; forgetting to clear setCustomValidity leaves a field permanently invalid.
Modern & future tech fit
Constraint Validation API + novalidate is the standard bridge between native semantics and custom UI; frameworks and Web Components (ElementInternals validity, formAssociated, setValidity) integrate with the same states; :user-invalid remains useful for styling. Server-action/SSR frameworks (Remix, Next.js Server Actions, classic action/`method` forms) can progressively enhance with real action/method; a plain client-side React 19 form action still depends on JS.

Mistakes found in the shared file
- None — accurate.
Correct definition / sentence
novalidate is a <form> attribute that suppresses the browser's native validation bubbles on submit so you can implement your own validation messages and error display — while the constraint attributes and Validity API remain available, and server-side validation is still mandatory.

Example (current HTML + JS)
<form id="signup" action="/signup" method="post" novalidate>
  <label for="email">Email</label>
  <input id="email" name="email" type="email" autocomplete="email"
         required aria-describedby="email-error">
  <p id="email-error" class="error" hidden>Enter a valid email address.</p>

  <button type="submit">Sign up</button>
  <button type="submit" formaction="/draft" formnovalidate>Save draft</button>
</form>
const form = document.querySelector("#signup");
form.addEventListener("submit", async (e) => {
  if (!form.checkValidity()) {
    e.preventDefault();
    // show each error with aria-describedby + aria-invalid, focus first invalid
    return;
  }
  e.preventDefault();
  const res = await fetch(form.action, { method: "POST", body: new FormData(form) });
  // handle response + server-side errors with the same aria wiring
});
10. HTML.03.10 — Form submission semantics [P1]
Detailed explanation
Use a real <form> element with a real submit button and proper submission attributes:
- <form action="…" method="get|post"> — method default is get (named controls appended to URL — search/filters); post sends a body (mutations). action defaults to the current URL. enctype="multipart/form-data" is required for file uploads (default is application/x-www-form-urlencoded). Other attributes: target, rel, name, autocomplete, novalidate.
- method="dialog" inside <dialog> closes the dialog on submit (no HTTP request); the submit button's value becomes the dialog's returnValue.
- Only named, enabled controls submit; unchecked checkboxes/radios are omitted; readonly controls submit; disabled controls do not. The triggering submit button's name/`value` is included.
- Per-button overrides: formaction, formmethod, formenctype, formnovalidate, formtarget (e.g. different endpoint or skip validation).
- form="id" on controls lets inputs/buttons outside the <form> belong to it (sticky footers, tables, etc.).
- Button type matters: inside a form, <button> defaults to type="submit"; always set type="button" for non-submit actions (cancel, add another) to avoid accidental submissions.
- Forms cannot be nested.
- Enter key / implicit submission: Enter in a single-line field submits the form when there is a submit button; a clickable div breaks this. (Spec nuance: with no submit button, a form may still implicitly submit if it has only one field that blocks implicit submission — another reason to always include a real submit button.)
- Modern API: form.requestSubmit() triggers validation + submit event (unlike legacy form.submit(), which skips both); SubmitEvent.submitter identifies which button triggered; new FormData(form, submitter); the formdata event (lets custom elements append data).
- SPA pattern: real <form onSubmit={…}> + e.preventDefault(); React 19 form actions / Next.js Server Actions / Remix <Form> build on the real form and server-action/SSR frameworks can progressively enhance with real action/`method`; a client-only SPA form still depends on JS.
- Security: CSRF tokens as hidden inputs, POST for state changes, server validation always (client validation is UX only).
Why we use it
Enter-to-submit, autofill, password managers, passkey autofill, native validation, implicit submission, and accessibility all rely on a real form + submit button. Correct HTTP semantics: GET for search/read (shareable URLs), POST for mutations, multipart for uploads, CSRF protection. Progressive enhancement and no-JS fallback; testing/automation (getByRole("form") when the form is named, getByRole("button")). Password managers won't save credentials reliably without a real <form> + submit button.

Where we use it
Every data-entry UI: login/signup, checkout, search (<search> or role="search" + GET form), settings, contact, newsletter, file upload, modal dialogs (method="dialog"), SPA route forms, server-action forms.

Why this syntax / if not used
- <form> + <button type="submit"> gives keyboard behaviour, implicit submission, validation, and autofill for free; a div with onClick reimplementation loses Enter/submit, form semantics, validation, password-manager saving, and form context for AT.
- method="get" for search vs post for mutations isn't cosmetic — it affects caching, bookmarks, CSRF, and idempotency.
- Setting action/`method` means the form still works without JS; JS can intercept for SPA behaviour.
- form attribute beats wrapping-markup hacks or moving nodes; formnovalidate on "Save draft" vs novalidate on the form gives per-action control; type="button" on secondary actions prevents surprising submissions.
- If not used/misused: Enter key does nothing; password managers won't save; native validation doesn't run; search not bookmarkable (POST) or state-changing action leaks into history (GET); clickable div is not focusable/announced (WCAG 2.1.1, 4.1.2); missing name → no data; missing enctype="multipart/form-data" → broken uploads; button default type causes unintended submits; nested forms break parsing; form.submit() used instead of requestSubmit() skips validation and submit handlers.
Modern & future tech fit
Passkeys/WebAuthn and password managers depend on a real form + autocomplete + submit button; <search> element (Baseline 2023) exposes the search landmark; React 19 form actions, Next.js Server Actions, and Remix/React Router <Form> move back to native form semantics with progressive enhancement; form-associated custom elements participate via ElementInternals.setFormValue(), form/`labels`, the formdata event, and formDisabledCallback; form.requestSubmit(), SubmitEvent.submitter, FormData, and the formdata event are the modern JS surface; method="dialog" integrates with native <dialog>; AI browser agents/voice control/automation rely on real forms, named controls, labels, types, autocomplete, and submit buttons.

Mistakes found in the shared file
- None — accurate.
Correct definition / sentence
Form submission semantics means using a real <form> with a submit <button>, action, and method (plus name on controls) so Enter, autofill, password managers, native validation, and accessibility all work — instead of a div with an onClick handler.

Example (current HTML + JS)
<!-- Search: GET, shareable, search landmark via <search> -->
<search>
  <form action="/search" method="get">
    <label for="q">Search</label>
    <input id="q" name="q" type="search">
    <button type="submit">Search</button>
  </form>
</search>

<!-- File upload -->
<form action="/upload" method="post" enctype="multipart/form-data">
  <label for="avatar">Profile photo</label>
  <input id="avatar" name="avatar" type="file" accept="image/*">
  <button type="submit">Upload</button>
</form>

<!-- Controls outside the form via form attribute -->
<form id="checkout" action="/checkout" method="post">
  <label for="email">Email</label>
  <input id="email" name="email" type="email" autocomplete="email" required>
</form>
<button type="submit" form="checkout">Pay now</button>
<button type="button" onclick="history.back()">Cancel</button>

<!-- SPA: real form, prevent default -->
<form onSubmit={handleSubmit}>
  <label htmlFor="email">Email</label>
  <input id="email" name="email" type="email" required />
  <button type="submit">Save</button>
  <button type="button" onClick={cancel}>Cancel</button>
</form>
// Modern programmatic submission (fires validation + submit event + submitter)
form.addEventListener("submit", (e) => {
  e.preventDefault();
  const data = new FormData(form, e.submitter);
  // ...
});
Current & future technology summary — why §3 is future-proof
Technology / trend	§3 concepts it depends on
Screen readers (NVDA, JAWS, VoiceOver, TalkBack, Narrator)	labels, fieldset/legend, aria-describedby, aria-invalid, live regions
Voice control (Voice Access, macOS Voice Control)	visible label = accessible name (2.5.3), labels, buttons
Password managers, passkeys/WebAuthn, OS autofill	real <form> + submit button + autocomplete tokens (username webauthn, current-password, new-password, one-time-code, cc-*)
Mobile virtual keyboards	type, inputmode, enterkeyhint, autocomplete
Modern CSS	:user-invalid / :user-valid, :has(), appearance: base-select + <selectedcontent> customizable select
Web Components	formAssociated, ElementInternals (labels, setFormValue, setValidity, ariaLabel, formDisabledCallback), ARIA reflection (ariaLabelledByElements, Baseline 2025)
SPA / full-stack frameworks	native <form> + actions: React 19 forms/actions, Next.js Server Actions, Remix <Form>, Angular/Vue forms; useId for stable IDs
AI browser agents & automation	accessibility tree: accessible names, roles, descriptions, invalid/required states, real forms and submit buttons; Playwright getByLabel/`getByRole`
Mobile/PWA form UX	VirtualKeyboard API (overlaysContent, env(keyboard-inset-height)) in Chromium-based browsers + inputmode as portable baseline
Compliance & procurement	WCAG 2.2 AA, EAA (June 2025), ADA Title II (WCAG 2.1 AA); 3.3.1, 3.3.2, 3.3.3, 2.5.3, 4.1.2, 4.1.3
Security	"server-side validation, CSRF tokens, POST for mutations; autocomplete=""off"" is not a security control"
Summary — §3 mistake status for all 10 concepts
ID	Concept	Mistake now?	Notes
HTML.03.01	label association	✅ None	Deep note accurate; covers labelable elements, association, name computation, hidden labels, edge cases, modern tech
HTML.03.02	Input type selection	✅ None	Optional nuance: number not for cards/OTP/phone/postal
HTML.03.03	autocomplete tokens	✅ None	All tokens valid
HTML.03.04	inputmode	✅ None	Accurate
HTML.03.05	Native validation	✅ None	Accurate
HTML.03.06	Fieldset and legend	✅ None	Accurate
HTML.03.07	Error message wiring	✅ None	Accurate
HTML.03.08	Required vs optional	⚠️ Minor redundancy	required + aria-required → native required alone is enough (line 557)
HTML.03.09	Novalidate	✅ None	Accurate
HTML.03.10	Form submission semantics	✅ None	Accurate
Bottom line: §3 is factually accurate and future-proof — built on native HTML semantics that current browsers, screen readers, password managers/passkeys, framework server actions, AI browser agents, and accessibility law all rely on. The only suggested edit to the shared file is removing the redundant aria-required from line 557.