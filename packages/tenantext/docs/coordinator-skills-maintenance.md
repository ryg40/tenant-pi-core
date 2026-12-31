# Maintain the coordinator skills

This page is for a person who changes or adds a skill in `skills/coordinator-skills/`. [The coordinator skills](../skills/coordinator-skills/README.md) is the page for users.

## The parts of a skill

Each folder is one skill with a `SKILL.md`, an `agents/openai.yaml` and a `CREDITS.md`. `resources.skills` of `coordinator-skills` in `config/manifest.json` names the shipped ones. The `description` of `SKILL.md` says when to use the skill. Put each new skill into the table of the README too.

- **Pi** loads the short commands from `prompts/` through `pi.prompts` in `package.json`, not as a resource of the component. `prompts/context-swarm-review.md` names the `SKILL.md` to read, because Pi does not show the model a skill that only the user starts.

## Rules for a cross-skill call

A skill that needs another skill says: "Load the <name> skill: the Skill tool in Claude Code, a read of its SKILL.md in Pi." The case of the first letter is free. The rest is exact, with single spaces. `<name>` is a skill of this component, or a kit skill such as `herdr`.

A skill that only the user starts is never loaded from another skill. Its `SKILL.md` has `disable-model-invocation: true`: `grill-me`, `to-spec`, `to-tickets`, `wayfinder`, `retro`, `catch-up`, `dummies`, `context-swarm-review`, `sharpen` and `show-me`.

`tests/test_skill_invariants.py` checks these rules in each `.md` file of a skill folder and in the README of the component.

## Credits rule

Each skill folder has a `CREDITS.md`; without it, the same test fails.

- For an adapted skill, it names the upstream source, path, version and commit and the licence, and lists the changes from that commit in two to five bullets. The licence text is in `licenses/` of this package, and `THIRD_PARTY_NOTICES.md` names the source.
- An original skill says that it is original and names the kit parts that it uses.

| Upstream | Licence text in `licenses/` | Skills |
| --- | --- | --- |
| `mattpocock/skills` | `mattpocock-skills-MIT.txt` | Each skill that no other row names, and `pr` without its visual menu |
| `humanlayer/skills`, with credit to Dex Horthy | `humanlayer-skills-MIT.txt` | `show-me`, the visual menu of `pr` |
| `warpdotdev/common-skills` | `warp-common-skills-MIT.txt` | `skill-doctor` |
| `DietrichGebert/ponytail` | `ponytail-MIT.txt` | `ponytail-audit` |
| `t3dotgg/tstack` | `tstack-MIT.txt` | `council`, `catch-up` |
| `ketchup` | `ketchup-MIT.txt` | `catch-up` |
| `cursor/plugins`, `cursor-team-kit` | `cursor-team-kit-MIT.txt` | `loop-on-ci`, `fix-ci`, `fix-merge-conflicts`, `deslop`, `workflow-from-chats` |
| `cursor/plugins`, `pstack` | `pstack-MIT.txt` | `arena`, `sharpen`, `technical-writing`, `unslop` |
| None: original skills of the kit | None | `bash-to-skills`, `context-swarm`, `context-swarm-review`, `dummies`, `tenant-design` |

## What is not verified

The commands `/arena`, `/bash-to-skills` and `/sharpen` in a live session of each agent program, and the prompt `/context-swarm-review` in a live Pi session.
