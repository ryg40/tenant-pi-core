# Credits

The text of this skill is adapted for this kit from an upstream skill.

| Item | Value |
| --- | --- |
| Upstream source | `cursor/plugins` (https://github.com/cursor/plugins) |
| Upstream path | `pstack/skills/technical-writing/SKILL.md` |
| Upstream version | no release tag; commit `af458a9b16b38f5777f6961c27cd628910380dfa` |
| Licence | MIT |
| Copyright | 2026 Lauren Tan |

The frontmatter `name` and the body text are from upstream, except for the changes below. The file `agents/openai.yaml` is new. The upstream licence text and its copyright notice are in [`licenses/pstack-MIT.txt`](../../../licenses/pstack-MIT.txt) of this package. The changes are under the MIT licence of this package.

## Changes from the pinned upstream commit

- The description names the requests that load the skill and those that belong to `pr` and `writing-for-agents`. A model can start the skill; upstream lets only the user start it.
- New section "What comes first": the order of rules when they differ, only the named documents, no lost or added fact, and no change of a recommendation, an option, a possibility or a doubt.
- A page with mixed modes is split only when the task allows new pages. Otherwise the split is a proposal. Upstream always splits.
- A long sentence with one thought stays only up to the word limits of the skill. Upstream sets no limit in that place, which contradicts its own limits.
- The `pr` skill owns the PR body and its form. The upstream rules for PR descriptions are left out; the rule for commit messages stays.
- The reference to `unslop` has the form of the kit for a cross-skill call.
- A new code snippet follows the indentation of the project. Upstream always uses tabs, which breaks YAML and other formats.
