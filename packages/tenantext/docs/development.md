# Develop tenantext

This page is for a person who changes the package. All paths are in `packages/tenantext`. To use the package, read [the README](../README.md).

## Tests

First install the dependencies and link the three Pi packages as in [the package tests](../../../docs/packages.md#tests). The tests and the type check need these links. Then run in `packages/tenantext`:

```sh
npm test
npm run typecheck
python3 -m unittest discover -s skills/herdr/tests
python3 -m unittest discover -s tracker/tests -t .
```

The last two need no npm package, and no Herdr server. The extensions need no runtime dependency.

The qualification of the kit (`scripts/pi_update.py qualify`) loads each extension and skill in a profile of `install.sh`, with no session. See [the package guide](../../../docs/packages.md#tenantext-packagestenantext).

## Layout

`pi.extensions` of `package.json` lists the extensions that Pi loads, each as `extensions/<name>/index.ts`. Keep these paths, because profiles with filters name them. The skills are `skills/herdr/SKILL.md`, `skills/tracker-site/SKILL.md`, `skills/coordinator-skills/<skill>/SKILL.md` and `skills/knowledge-skills/<skill>/SKILL.md`. The prompts are in `prompts/`.

| Path | Content |
| --- | --- |
| `extensions/` | The entry points, the Codex routing, the context meter and the footer |
| `src/` | The extension `tenantext`: `index.ts` (events, command, status), `rules.ts` (rule block, its version and the one line `PLAIN_LANGUAGE_LINE`), `guard.ts` (states of the guard), `report.ts` (context report) and `settings.ts` (`tenantext/settings.json`). `guard.ts` and `report.ts` are pure |
| `shared/` | Modules that the extensions import, with `.d.mts` types: `command-rules.mjs` (rules and matcher) and `bash-mode-rules.mjs` (tools, image rule, script rule, state files) |
| `shared/commands/` | The prompts `tenantext:<command>` that `install.sh` links: copies of `skills/herdr/commands/`. A test compares them |
| `tracker/` | The restart briefs: `brief.py` and `render.py` (parser, validator, HTML), `paths.py` (packets for a fresh agent; it executes nothing), `handoff.py` (the next prompt), `refresh.py` (the stages), tests and fixtures |
| `test/` | The unit tests |
| `licenses/` | Third-party license texts: the Codex quota fork and the adapted coordinator skills |
