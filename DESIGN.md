# NK QBank design direction

Read [AGENTS.md](AGENTS.md) first. Canonical product context is
[.project-memory/PRODUCT.md](.project-memory/PRODUCT.md).

The owner likes the current look (confirmed 2026-12-26). Refine it; do not
redesign it. No replacement visual system or new product architecture is
authorized, and this file wins over any design skill's own taste.

## The look

Black and white, in light and dark. Ink on neutral surfaces, hairline borders,
Geist type. **Colour only carries meaning**; it never decorates. There is no
brand accent hue: the primary action is simply the inverse of the page.

The tokens at the top of `app/src/main/assets/app.css` (`--nkg-*`) are the source
of truth. Use a token, never a raw hex value. The main ones:

| Role | Token | Light | Dark |
|---|---|---|---|
| Page canvas | `--nkg-bg-subtle` | `#fafafa` | `#000000` |
| Card, option, question screen | `--nkg-surface`, `--nkg-bg` | `#ffffff` | `#0a0a0a` |
| Icon tile, segmented track | `--nkg-surface-2` | `#f5f5f5` | `#161616` |
| Hairline / stronger border | `--nkg-border` / `--nkg-border-strong` | `#e5e5e5` / `#d4d4d4` | `#262626` / `#383838` |
| Text: main / secondary / quiet | `--nkg-fg` / `--nkg-fg-2` / `--nkg-fg-3` | `#171717` / `#4d4d4d` / `#666666` | `#ededed` / `#b4b4b4` / `#999999` |
| Primary action, selected tab or pill | `--nkg-inverse-bg` with `--nkg-inverse-fg` | `#171717` on white text | `#ededed` on near-black text |
| Focus ring | `--nkg-focus` | `#0062cc` | `#4fa3ff` |

Colours with a meaning (each has matching `-bg` and, except orange, `-border` tokens):

- **Green** correct, completed, improved. `#0a7d35` / `#46c96f`.
- **Red** incorrect, mistakes, regressed, destructive. `#c9252c` / `#ff6b70`.
- **Amber** skipped or omitted, warnings. `#a35200` / `#f5a524`.
- **Orange** a live streak only. `#e5530b` / `#ff8a3d`.
- **Blue** focus and information. `#0062cc` / `#4fa3ff`.
- **Subject accents** (`--nkg-subj-*`) colour a subject's glyph, never a surface.
  A few subjects are violet; that is their identity mark, not an app accent.

Outcomes always have a readable text label or icon as well as colour.

## Type, shape and layout

- Geist for text; Geist Mono with tabular figures for small data (timers,
  counts, axes, chips). Large figures stay in Geist. Both ship offline.
- Page title 28px (30px from 768px) at 600; section heading 17px at 600; body 15px;
  meta 13px and 12px. Questions are 17px/1.62 and options 15.5px, both at
  regular weight. The owner declined a bold question line.
- Radii 6 / 8 / 12 / 16px (`--nkg-r-*`). Cards are flat with a hairline and no
  shadow; shadows belong to floating things (sheets, menus, toasts).
- Gutters 16px, 24px from 768px. Main pages use a 720px column and Insights up
  to 1080px. A question, its options, the recall dock and the footer share a
  740px measure.
- Today's focus is the one inverse region on Home; in dark mode it is a raised
  surface instead of a light slab.
- Icons are single-colour Phosphor glyphs in the current text colour, vendored
  offline. Keep familiar meanings, accessible labels and target sizes.
- Theme follows Light, Dark or System. Check every change in both.

## Interaction

Interactions acknowledge the action immediately. Durable question commits still
precede success feedback. No animation, debounce, timeout or transition gates an
answer, navigation, filter or save. Repeated question solving stays quiet:
preserve current haptics, immediate press feedback and in-place CBT/rating/bookmark
updates. Preserve reduced-motion feedback without spatial movement. Buttons
spring on press; answer options and links do not move (see `DECISIONS.md`).

Priorities: keep the question and its figures mounted during answer feedback;
keep filter controls, keyboard focus and reading position stable; enlarge small
common targets; keep dense charts useful with keyboard access. Preserve
source-native study content, source visuals, the fixed question footer,
responsive navigation and the approved streak.

## Traps

- `app.css` still contains older violet and warm-paper rules, including the
  `--nk-*` tokens and the comment in `nk-visual-refinement-v1`. The Geist rules
  override them on screen. Do not copy them or treat them as the palette; check
  computed styles before changing a rule.
- Dated design docs describe the look of their day. The violet and warm-paper
  direction in [docs/VISUAL_REFINEMENT_2026-10-03.md](docs/VISUAL_REFINEMENT_2026-10-03.md)
  and [docs/INTERACTION_QUALITY_2026-10-03.md](docs/INTERACTION_QUALITY_2026-10-03.md)
  is history. How the current look was built:
  [docs/GEIST_REDESIGN_PREVIEW_2026-10-08.md](docs/GEIST_REDESIGN_PREVIEW_2026-10-08.md)
  and [docs/GEIST_POLISH_2026-10-08.md](docs/GEIST_POLISH_2026-10-08.md).
