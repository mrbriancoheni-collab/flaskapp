# Grittie Platform — Development Standards

## Mobile-First. Always.

Every page, feature, and component built for this platform must be designed mobile-first. No exceptions.

### What mobile-first means here

- **Design for 390px first.** The layout must be fully usable on an iPhone 15 screen before you think about desktop.
- **Single-column base.** Default to `grid-cols-1` or stacked `flex-col`. Add columns with `sm:` or `md:` prefixes for wider screens.
- **Tables scroll, never squish.** Every `<table>` must be wrapped in `<div class="overflow-x-auto -mx-4 px-4 sm:mx-0 sm:px-0">`. No bare tables.
- **Touch targets are 44px minimum.** Buttons and links need at least `py-2.5 px-3` or `min-h-11`. No tiny tap targets.
- **iOS Safari viewport.** Use `h-[calc(100dvh-Npx)]` not `100vh` for full-height containers. Dynamic viewport height prevents address-bar cutoff.
- **Sticky CTAs.** Primary actions (Save, Submit, Continue) should be in a `fixed bottom-0` bar on mobile with `safe-bottom` padding.
- **autocomplete on every input.** `email` → `autocomplete="email"`, phone → `autocomplete="tel"`, OTP → `autocomplete="one-time-code" inputmode="numeric"`, passwords → `autocomplete="current-password"` or `autocomplete="new-password"`.

### Responsive breakpoint pattern
```html
<!-- Always start single column, stack up -->
<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">

<!-- Stats/KPI rows: 2-col on mobile, more on larger -->
<div class="grid grid-cols-2 sm:grid-cols-4 gap-3">

<!-- Every table -->
<div class="overflow-x-auto -mx-4 px-4 sm:mx-0 sm:px-0">
  <table class="min-w-full text-sm">...</table>
</div>
```

---

## Simplicity

- **One clear action per screen.** Don't pile buttons. The most important action is the biggest, most prominent element.
- **Progressive disclosure.** Show the essential first. Hide advanced options behind a toggle or secondary step.
- **Labels over icons alone.** Icons can accompany labels but never replace them on critical actions. Users on mobile don't hover to see tooltips.
- **Short copy.** Every label, tooltip, and empty state should be one sentence or less. Users are on their phone.
- **No jargon.** Platform terms (CPC, ROAS, LSA) are fine — internal code names are not. Write for the business owner, not the developer.

---

## Accuracy and completeness

- **Real data, no placeholders.** Never render `—`, `0`, or empty cells when data is available. If data is loading, show a skeleton. If it's genuinely missing, say why and what to do.
- **Every action confirms.** Destructive or irreversible actions (delete, disconnect, override) require a confirmation step — a modal or inline confirm button, never just one tap.
- **Errors explain and direct.** Error messages say what happened and what to do next. Never just "Something went wrong."
- **Empty states are actionable.** Every empty state has a headline, one sentence of context, and a CTA. No blank white boxes.

---

## Code standards

- Tailwind for all layout and styling. No inline `style=` for anything a Tailwind class covers.
- No hardcoded pixel widths over 400px on containers (use `max-w-` classes instead).
- Flask/Jinja templates extend `base_app.html` for authenticated pages or `base_public.html` for public pages.
- JS: use `fetch` with CSRF token from `<meta name="csrf-token">`. No jQuery for new code.
- Forms: always `method="post"` with `<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">`.
- New routes go in the relevant blueprint (`wp_bp`, `google_bp`, `fbads_bp`, etc.), never in the main app file.
