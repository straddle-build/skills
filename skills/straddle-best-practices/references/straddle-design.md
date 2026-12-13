# Straddle design for generated views

Build one offline HTML file for the developer reviewing the plan. Lead with what changes and what needs a decision. Keep exact file paths, API names, account scope, and retry rules available for review. Never invent facts to fill a section.

This portable subset comes from `straddleio/design` 6.8.0 at `2556610a12859bebdfe0d16f5d7e604314a3b570`. Version 6.9.0 at `cb542d9` has identical design sources: `DESIGN.md` 2.6.0, `styles/tokens.css`, `styles/palette.css`, `styles/straddle-typography.css`, and `styles/fonts.css`. The CSS below resolves aliases and palette calculations so the file needs no private packages, build step, or network connection.

## In a generated view

Follow the [HTML structure](show-me.md#html-structure) for the plan review. Use one inline `<style>`. Define `--background`, `--card`, `--foreground`, `--muted-foreground`, and `--ring` in both themes. Copy other tokens only if the view uses them. Use `var()` for their roles. Load Geist and Geist Mono only if installed locally. Use the system fallbacks otherwise. No `@font-face`, imports, external URLs, scripts, or remote assets.

- Keep the page and primary tables on `--background`, never pure white or black. Use `--table-header` and soft `--border-row` hairlines. Put the decision summary in a recessed `--well` or on the page. A bounded object such as a flow step can use `--card` with a hairline and `--shadow-card`. White is correct for the light card. Never nest cards or wrap a table or a whole section in a card.
- Follow the Nesting Corners Rule. Step down from 8px cards to 6px controls and 5px badges. Use 4, 8, 12, 16, 24, and 32px gaps. Keep a heading closer to its content than to the preceding section.
- Follow the Grey Diagram Rule. Draw funds-flow (`ol.flow`), architecture, and lifecycle diagrams in neutral greys and ink. Use `--card`, `--well`, `--border`, `--foreground`, and `--muted-foreground`. Keep every node, connector, marker, and label neutral. No status fills, brand accents, or product hues in the flow.
- State the plan status in words. Show human status labels in neutral ink. Pair any colored mark with text or a distinct shape so status never relies on color alone. Print a raw API status like `on_hold` verbatim in neutral mono. Keep product hues for the assigned products, not states, amounts, or decoration.
- Underline `--link` text. Primary actions use ink in light mode and Terminal Green in dark mode. A read-only plan has no approval button. Reserve Spark Green for a dark-mode brand mark, never focus, status, or text. Omit gradients, glow, decorative icons, and motion.

## Light-mode tokens

Use the Foundation hex values for the page, ink, marks, and products. The remaining colors come from the semantic tokens.

```css
:root {
  color-scheme: light dark;
  --background: #f9f9fa;
  --card: #ffffff;
  --well: #f2f4f5;
  --table-header: oklch(0.986 0.00144 250);
  --ink-ground: #0e1824;
  --on-ink: oklch(0.97 0.01 250);
  --foreground-strong: #13161a;
  --foreground: #282828;
  --muted-foreground: #484848;
  --border: oklch(0.18 0.03 255 / 0.1);
  --border-row: oklch(0.18 0.03 255 / 0.06);
  --hairline: 1px;
  --shadow-card: 0 0 1.5px oklch(0.18 0.03 255 / 0.035), 0 2px 5px oklch(0.18 0.03 255 / 0.05);
  --primary: oklch(0.17 0.016 250);
  --primary-foreground: oklch(0.97 0.01 90);
  --ring: oklch(0.17 0.016 250);
  --link: oklch(0.25 0.006 85);
  --accent-brand: #077952;
  --status-idle: #909090;
  --status-preparing: #4295de;
  --status-in-flight: #b38b00;
  --status-done: #15a563;
  --status-attention: #e07300;
  --status-failed: #ed4a49;
  --status-stopped: #9484e2;
  --success: oklch(0.54 0.14 150);
  --warning: oklch(0.67 0.18 57);
  --warning-text: oklch(0.5 0.11 78);
  --info: oklch(0.52 0.104 235);
  --destructive: oklch(0.54 0.22 27);
  --destructive-text: oklch(0.5 0.2 27);
  --badge-success-bg: oklch(0.9356 0.0196 150);
  --badge-success-fg: oklch(0.42 0.11 150);
  --badge-warning-bg: oklch(0.95 0.04 80);
  --badge-warning-fg: oklch(0.32 0.06 70);
  --badge-info-bg: oklch(0.95 0.025 235);
  --badge-info-fg: oklch(0.3 0.06 235);
  --badge-error-bg: oklch(0.9448 0.0264 27);
  --badge-error-fg: oklch(0.47 0.19 27);
  --tone-pay-by-bank: #077952;
  --tone-identity: #bc3b32;
  --tone-bridge: #008179;
  --tone-bedrock: #0072be;
  --tone-watchtower: #a2429c;
  --tone-embed: #7446e5;
  --radius-card: 8px;
  --radius-control: 6px;
  --radius-badge: 5px;
  --font-sans: "Geist", ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  --font-mono: "Geist Mono", ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
}
```

On a light `--well`, use these darker status marks for contrast. Add `data-slot="well"` to the recessed element. Keep the standard marks on the page and in dark mode.

```css
@media (prefers-color-scheme: light) {
  [data-slot="well"] {
    --muted-foreground-3: oklch(0.52 0.004 250);
    --tone-blue: oklch(0.54 0.146 248);
    --tone-violet: oklch(0.54 0.225 290);
    --warning-mark: oklch(0.6 0.15 62);
    --pending-border: oklch(0.62 0.13 85);
    --status-idle: var(--muted-foreground-3);
    --status-preparing: var(--tone-blue);
    --status-in-flight: var(--pending-border);
    --status-done: var(--success);
    --status-attention: var(--warning-mark);
    --status-failed: var(--destructive);
    --status-stopped: var(--tone-violet);
  }
}
```

## Dark-mode tokens

Override the light defaults on the same root. Keep the ink ground, its text, and the primary foreground in both themes.

```css
@media (prefers-color-scheme: dark) {
  :root {
    --background: #0a1016;
    --card: #131b24;
    --well: #060a0f;
    --table-header: oklch(0.176 0.026 250);
    --foreground-strong: #f3f5f8;
    --foreground: #e8e8e8;
    --muted-foreground: #c4c4c4;
    --border: oklch(1 0 0 / 0.1);
    --border-row: oklch(1 0 0 / 0.045);
    --shadow-card: 0 1px 2px oklch(0 0 0 / 0.3);
    --primary: #077952;
    --ring: oklch(0.96 0.008 90);
    --link: oklch(0.88 0.006 270);
    --accent-brand: #0ded62;
    --status-idle: #ababab;
    --status-preparing: #008aed;
    --status-in-flight: #e9c025;
    --status-done: #00a15b;
    --status-attention: #e47100;
    --status-failed: #ed4a49;
    --status-stopped: #8869f2;
    --success: oklch(0.74 0.15 156);
    --warning: oklch(0.75 0.17 56);
    --warning-text: var(--warning);
    --info: oklch(0.68 0.13 232);
    --destructive: oklch(0.64 0.2 25);
    --destructive-text: oklch(0.72 0.16 25);
    --badge-success-bg: oklch(0.3 0.045 150);
    --badge-success-fg: oklch(0.76 0.15 156);
    --badge-warning-bg: oklch(0.3 0.05 88);
    --badge-warning-fg: oklch(0.88 0.1 88);
    --badge-info-bg: oklch(0.3 0.045 250);
    --badge-info-fg: oklch(0.83 0.085 250);
    --badge-error-bg: oklch(0.3 0.05 27);
    --badge-error-fg: oklch(0.74 0.16 25);
    --tone-pay-by-bank: #00c661;
    --tone-identity: #f57567;
    --tone-bridge: #00bcb1;
    --tone-bedrock: #54a7f2;
    --tone-watchtower: #d180ca;
    --tone-embed: #a191f1;
  }
}
```

## Color roles

Use a product mark or swatch only beside the product it identifies. Pay by Bank uses green, Identity coral, Bridge aqua, Bedrock blue, Watchtower magenta, and Embed violet. Keep unlisted products neutral. `--status-*` colors are for marks, not body text. Use `--status-attention` for a decision that needs a person and `--status-done` for a completed step. Use the paired badge inks and fills together, never a warning or destructive fill as text.

## Type roles

Use Geist for words. Set headings in sentence case at weight `500` with `text-wrap: balance`. Put no kickers, eyebrows, or category pills above them. Use `text-wrap: pretty` on prose.

| Role | Size / weight / line height | Treatment |
| --- | --- | --- |
| Page title | 28px / 500 / 1.15 | Sans, `-0.03em`, strong ink |
| Section | 18px / 500 / 1.333 | Sans, `-0.012em` |
| Body | 16px / 400 / 1.5 | Sans, 500 for emphasis |
| Caption | 13px / 400 / 1.5 | Sans, muted ink |
| Label | 12px / 500 / 1.4 | Sans |
| Data in prose | 16px / 400 / 1.4 | Mono, tabular |

Use `--font-mono` with `font-variant-numeric: tabular-nums` for paths, endpoints, headers, codes, IDs, and raw timestamps. Preserve spelling and case. Outside tables, use mono for amounts, rates, and counts too.

Follow the Table Rule. Set body cells on one 13px baseline, including code. Reserve Geist Mono for verbatim machine strings. Right-align human dates, amounts, rates, and counts in tabular Geist Sans under matching headers. Left-align text. Give the lead column medium weight.

## Reflow and keyboard access

Use a viewport meta tag with `width=device-width`, landmarks, one `h1`, ordered headings, and semantic tables. Start with a `.skip-link` to `#main-content`. Keep reading order in the markup. Set `min-width: 0` on grid and flex children. Stack the flow before labels collide.

Keep wide tables flat. Give each `.table-wrap` a distinct `aria-label`, `tabindex="0"`, `role="region"`, and `overflow-x: auto`. Keep the lead column visible. Pin it only where the remaining space fits the longest identifier. Keep paths, identifiers, and short labels intact with `white-space: nowrap`. Let prose wrap at word boundaries. Limit `overflow-wrap: anywhere` to long strings outside tables. Don't hide page overflow.

Check 1440px, 390px, and 320px in light and dark mode. Tab to the skip link and each scroll region. Use `:focus-visible { outline: 2px solid var(--ring); }` on both. Check WCAG AA contrast against each actual background, at least 4.5:1 for normal text and 3:1 for large text, status marks, and focus rings. Verify that the whole page fits without sideways scrolling.
