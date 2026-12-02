# `_ds/` — the ObserveOps design system, vendored

The **Agentic AI** settings screen (`Settings › Agentic AI › Overview`, the `ag*` block in all
three option files) is built from the DS's **real web components**, not from CSS-class
reproductions. The contract is explicit about this:

> Build with the REAL components — the framework-agnostic Web Components
> `@mtdt/observeops-ds-elements` … reconstructing from CSS classes is a fallback only.

## What is here

| file | what | why it is committed |
|---|---|---|
| `observeops-elements.umd.js` | **Local build of the DS repo, 13 Nov 2026** (copied 2 Dec 2026 from `motadata-design-system/components-lib/dist/observeops-elements.umd.cjs`, renamed `.js`, verbatim). Its package.json still says 0.1.240, but it is newer than npm 0.1.240: 73 `obs-*` elements, the 58 before plus 15 new — agent-result · ai-mark · availability-bars · availability-donut · help-card · kpi-card · metric-insight · metric-pane · mira-chat · notify · overview-card · progress · sparkline · stat-card · widget-picker. ⚠️ Those changes are UNCOMMITTED in the DS repo (github.com/niravbhatt1317/motadata-design-system) — a fresh clone or `npm install` gives the older bundle | registers the 47 `obs-*` custom elements. A `<script src>` works over `file://` **and** on GitHub Pages, so the prototypes keep opening with no build step |
| `observeops-ds.css` | `@mtdt/observeops-ds-css` **v0.1.7** (was v0.1.6), verbatim — its only change is a new `--chart-font-family` token, which the scoped token blocks do not carry yet | **NOT linked by any page.** It is the source the scoped token block in each option file is generated from — kept so a regeneration needs no network |

Both are public on npm, no auth:

```bash
npm install @mtdt/observeops-ds-elements @mtdt/observeops-ds-css @mtdt/observeops-ds-spec
```

⚠️ **Updated 1 Oct 2026** (elements 0.1.240 · css 0.1.7 · spec 0.1.260 since 15 Oct 2026 — a version-stamp-only release over 0.1.259, the conformance checker the
`_verify/*conf.py` scripts run from `node_modules/`). The gaps below were recorded against **0.1.166** —
the work-arounds in the pages are still in place and still harmless, but each one should be re-measured
before it is trusted or removed. The old bundle was checked side by side with the new one on the License,
Agentic AI and Compliance screens and the Free Text help dialog: identical results, no console errors.

## ⚠️ The CSS is deliberately not linked

`observeops-ds.css` declares its **light** values on `:root` and its dark ones under
`[data-theme='dark-theme']`. This prototype is the other way round — **dark is the default**
and light is `html[data-theme="light"]`. Linking it would put the whole page into the DS's
light theme while the prototype sits in dark, and would leak ~390 tokens (`--primary`,
`--border-color`, `--page-text-color`, …) onto the dashboard, the Log Explorer and Settings.

Instead each option file re-emits the same values **scoped to `#agPage,#agWiz`**, against this
file's theme convention. The `obs-*` elements read them through the cascade — custom properties
inherit into shadow DOM — so scoping costs the components nothing.

## Regenerating the scoped token block

If the CSS package is updated, re-extract with a **quote- and paren-aware** declaration
splitter. ⚠️ A naive `split(';')` corrupts the sheet: `--graph-bg` is a `url('data:image/svg+xml;…')`
whose value contains its own `;`, which leaves an unterminated string and silently drops
**every rule after the token block**. That happened once; the symptom was a page with correct
colours and no layout at all.

## Known gaps in v0.1.166, found while building this screen

- **⚠️ `obs-button` fires a consumer's `onclick` TWICE for one real click.** The most serious
  one here, because it is silent. A pointer click targets the component's INNER `<button>` (in
  its shadow root); that event is `composed`, so it crosses the boundary and runs the host's
  `onclick` once — and the component ALSO re-emits a click on the host, running it again.
  Measured 1 Sep 2026:

      inner.click()  ->  onclick fired 2x          host.click()  ->  onclick fired 1x

  It is invisible while every handler is idempotent, which is how it survived several green
  probe runs — every probe clicked the HOST. The first non-idempotent handler exposed it at
  once: a TOGGLE (`Advanced settings`) flipped twice and the panel never opened — a dead
  control that automated checks all called working.
  ⚠️ Any automated check of `obs-button` must click `el.shadowRoot.querySelector('button')`,
  not the host, or it tests something a user never does.
  ⚠️ `onchange` is NOT affected — obs-checkbox / obs-switch / obs-radio / obs-select each fire
  once (measured). The Agentic AI screen routes every `obs-button` `onclick` through a small
  same-handler/60ms guard (`agTap`).

- **⚠️ `obs-select` IGNORES A HOST NARROWER THAN 240px AND PAINTS OUTSIDE ITS OWN BOX.** Its
  shadow root's `.sel` div (and the `.trig` button inside it) is hardcoded to **240px**. Give
  the host `width:200px` and the host's border box really is 200px — while the control renders
  240px, spilling 40px past its own edge and over whatever is beside it. Measured 2 Sep 2026 on
  the per-task routing rows:

      host  x 837..1037  w=200   (getBoundingClientRect on the host)
      .sel  x 837..1077  w=240   (the shadow div it actually paints)

  ⚠️ **This is invisible to every DOM measurement.** `getBoundingClientRect()` on the host
  returns the honest 200px, so an assertion that "the select is inside its panel" passes while
  the control is visibly hanging out of it. It was found by counting PAINTED PIXELS in a
  screenshot — seven 30px-tall runs of border colour at x=1076, one per row, past the panel's
  1054 border. The same trap as the grip-mark measurement recorded in `CLAUDE.md`: a computed
  style is not what is on screen.
  ⚠️ The fix is to give the host **240px or more**; at 240 the box and the paint agree exactly.
  Do not try to shrink it with `overflow:hidden` on the host — that would clip the chevron
  rather than lay the control out correctly.

- **`obs-radio` renders a label and nothing else.** Its registry describes the `list` variant
  as "a mode chooser with per-option descriptions" and the Vue component has an `option` slot
  for it, but the web component accepts only `{value,label,disabled}` and escapes the label.
- **`obs-input` cannot show an icon in the field AT ALL — worse than the props being ignored.**
  `prefix-icon` / `suffix-icon` are documented in `elements-api.json` and read by the source,
  and the shadow root renders zero icons for them. The registry also lists `prefix` / `suffix`
  **slots**; those do not work either — the shadow root contains **no `<slot>` elements of any
  name**, so nothing in the light DOM is ever projected and a slotted `<obs-icon slot="prefix">`
  measures 0×0. Verified 1 Sep 2026 on 0.1.166.
  ⚠️ There is no way round it from the outside: the inner `<input class="field">` lives in the
  shadow root, so a consumer cannot add the left padding an overlaid icon would need. The DS
  ships no dedicated search element either (`search_components` routes a list search to
  "obs-toolbar `start` slot + obs-input"), so a toolbar search box in this build is a plain
  field. The Agentic AI toolbar leaves it plain rather than hand-drawing a magnifier.

- **⚠️ `obs-modal` OPENS EXACTLY ONCE — `hide()` does not settle its own state.** Measured
  17 Sep 2026 in isolation, on a bare page with nothing but the bundle:

      show()   ->  dialog.open true,  host.open true,   emits `show`
      hide()   ->  dialog.open false, host.open TRUE,   emits `close` and NO `hide`
      show()   ->  NOTHING AT ALL — no event, no error, the dialog stays shut
      hide()   ->  emits `close` AND `hide`,  host.open false
      show()   ->  works again

  The native `close` event never reaches the component's own `onClose`, so its internal
  "is it open" flag stays set and the next `show()` early-returns. The header ✕ and Escape
  take the same path (`cancel` → `close` → `dialog.close()`), so **every way out leaves it
  stuck** — it is not specific to `hide()`.
  ⚠️ **A SECOND `hide()` CLEARS IT** — that call finds the dialog already closed and runs the
  cleanup branch directly. That is the whole work-around; the widget editor's Formatting help
  dialog does it in its own open path, because `hide()` emits `close` and a settle inside a
  `close` listener would call `hide()` again.
  ⚠️ This is the same family as the recorded "obs-modal leaves `open` true after its own ✕",
  and it is worse than that note says: the stale flag is not cosmetic, it makes the component
  un-reopenable.
  ⚠️ **`.body` ALREADY HAS `overflow-y:auto`**, so the registry's known issue **F3** ("scrollable
  sets a fixed-height body with NO overflow — wrap content in `flex:1;min-height:0;overflow-y:
  auto`") is **fixed in this build and the registry has not caught up**. Measured in the bundle:
  `.body{padding:24px;overflow-y:auto;flex:1 1 auto}` and `.modal.scrollable .body{max-height:
  55vh}`. Re-check before adding the documented wrapper.

- **⚠️ EVERY QUIET `obs-button` VARIANT IS ~3:1 IN LIGHT THEME.** Measured 18 Sep 2026 off the
  painted pixels and then confirmed in each button's shadow root, on this prototype's tokens:

      variant             label ink    on fill      light      dark
      neutral-lightest    #7186a8      #e3e8f2      3.01:1     10.47:1
      neutral-lighter     #7186a8      #e3e8f2      3.01:1      7.73:1
      transparent         #7186a8      (surface)    3.51:1     12.33:1
      default             #1d2a3e      #ffffff     14.45:1     12.63:1
      primary-alt         #ffffff      #1d2a3e     14.45:1     12.63:1

  In DARK all five are fine; in LIGHT the three "quiet" variants paint the DS's own
  secondary-text colour on their own pale fill and land **under the 4.5:1 bar for a control
  label** — which is what they carry, not a hint. The registry lists no contrast finding for
  the button (its a11y section names only SF-001, the missing focus ring), so this is a new one.
  ⚠️ **IT BITES THE DECISION FLOW DIRECTLY**: `get_component('button')` routes "quiet utility in
  toolbar/list/grid/filter" to `neutral-lightest`, which is the correct *role* and an unreadable
  *render* in one of the two themes. The Edit-group drawer's Header banner field asked for it,
  shipped it, and moved to `default` once it was measured — see the note at `gEditPaint`.
  ⚠️ **A slotted label inherits from the shadow `.btn`, not from the host**, which is why the
  page cannot simply set a colour on the element: the flattened tree puts the `<slot>` inside
  `.btn`, so the variant's `color` wins. Overriding it means adopting a sheet into the shadow
  root (the corner-radius hook's mechanism) — which the conformance checker then reports as the
  variant "rendering off-reference", so the honest fix is to pick a variant that is legible.

- **⚠️ THE TWO MOST-USED QUIET VARIANTS HAVE NO `:hover` RULE AT ALL, AND THE TOKEN THAT
  EXISTS FOR IT IS DEAD CODE.** Measured 22 Sep 2026 by counting occurrences in the bundle:

      .v-neutral-lighter:hover     0 occurrences
      .v-neutral-lightest:hover    0 occurrences
      --neutral-button-hover-bg    0 occurrences   (never referenced by the shipped CSS)

  So `neutral-lightest` (**320×**, the catalogue's most-used variant) and `neutral-lighter`
  (17×) render with **no pointer feedback whatsoever**, while `get_component('button')`
  documents the hover state as *"bg darkens"* and routes every *"quiet utility in
  toolbar/list/grid/filter"* to exactly those two. The variants that DO define a hover are
  `.v-primary` (+ the navy-fallback family) and `.v-default`.
  ⚠️ **AND THE UNREFERENCED TOKEN IS OFF-RAMP IN DARK.** `--neutral-button-hover-bg` resolves
  to `#ecf1f9` light and **`rgb(70, 70, 70)`** dark — a raw grey it shares only with
  `--grid-header-solid-bg` and `--neutral-shadow-light`, in a theme whose every other surface
  is navy. Its light value is also *lighter* than the `#e3e8f2` it is the hover for, i.e. it
  moves a filled chip TOWARD a white page — the opposite of the documented "bg darkens".
  ⚠️ **Consequence for anything built here:** the DS cannot hand you a hover for a filled
  neutral control, so derive one from the palette's own ramp instead. The header's three icon
  buttons in `index.html` use `--chip-hover`, declared per theme as the product's **own next
  ramp step either side of `--tag-bg-color`** — `#485975` dark / `#dee5ed` light, which is one
  product token, `--pan-btn-border` (the pan buttons being the product's own small icon-only
  overlay controls, whose fill `--pan-btn-bg` is already `#2b394f`). See the comment at
  `.pagehead .btn.ico:hover`.

All of these are worked around at the call site — the `ag*` block, and (for `obs-modal` and
`obs-button`) the `cwFt*` / `gEdit*` blocks of `index.html`.
