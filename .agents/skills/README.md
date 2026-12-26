# Design skills

Third-party agent skills, copied unmodified from the sources below.
Codex reads this folder; Claude Code reads the symlinks in `.claude/skills/`.
Edit or update a skill here only, and read the diff before updating one.

`DESIGN.md` and the working rules in `AGENTS.md` win over any skill's advice.
In particular, a skill is not a reason to add motion or replace the visual system.

| Skill | Use it for | Source |
| --- | --- | --- |
| `impeccable` | Main design skill: critique, audit, polish, layout, type, colour | [pbakaus/impeccable](https://github.com/pbakaus/impeccable), version 4.5.0 |
| `emil-design-eng` | Component polish: press states, popovers, timing | [emilkowalski/skills](https://github.com/emilkowalski/skills) `82d613b2` |
| `review-animations` | Strict motion review; run it by name | same |
| `mobile-native` | Making the PWA and WebView feel native on phones and iPad | same |
| `break-ui` | Stress-testing a screen with worst-case data | same |
| `web-design-guidelines` | Accessibility and UX audit with `file:line` findings | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) `18e8440f` |

`emil-design-eng` and `review-animations` mention a `choreograph` skill for
staggered entrances. It is left out because the app adds no such motion.

Each folder keeps its licence file. `impeccable` is Apache-2.0 (with its upstream
`NOTICE.md`); the others are MIT. `agent-skills` declares MIT in its README but
ships no licence file, so `web-design-guidelines` carries the MIT licence from
Vercel's [web-interface-guidelines](https://github.com/vercel-labs/web-interface-guidelines),
where its rules come from.
