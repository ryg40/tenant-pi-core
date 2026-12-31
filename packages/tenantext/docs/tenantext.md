# The plain language rules, the startup guard and the context report

The extension `tenantext` has three functions. It asks the model for plain language. It blocks prompts that an extension sends before your first prompt, and reports other early requests. It shows where the tokens of the first request come from.

## Commands

| Command | Effect |
| --- | --- |
| `/tenantext` | Status: rules, guard, flagged events, request count, settings path |
| `/tenantext on`, `/tenantext off` | Language rules for this session |
| `/tenantext guard on`, `/tenantext guard off` | Startup guard for this session |
| `/tenantext save` | Store the present states as defaults for new sessions |
| `/tenantext settings` | A menu for the main and the footer settings. A change saves and applies at once |
| `/tenantext context` | The context report |
| `/tenantext rules` | Print the rule block that the model gets |
| `/tenantext help` | Command table |
| `/tenantext-decisions on`, `off`, `status` | Allow or block the next-move requests; see [the switch](context-meter.md#switch-tenantext-decisions) |

The rules and the guard are on by default. The settings are in `tenantext/settings.json` of the Pi agent directory of the profile.

## The language rules

The extension puts a short rule block into the system prompt on every turn. The block asks for plain language as ISO 24495-1:2023 describes it, and names the four principles in one line each. The models know the standard, so the block does not explain it.

The other lines are rules of the kit that the standard does not settle: what comes before the style, the exact text of code and paths, no greetings or closings, warnings, unverified facts, numbered steps, code blocks and no emoji.

- The block costs about 250 tokens per turn. Its text is stable, so the prompt cache of the provider holds it after the first request.
- It is a section of its own, `plain-language`. The sections of other extensions stay beside it. When an earlier extension returns a whole prompt, or Pi has no sections, the block goes before that prompt.
- The Travelr runner calls a model without this extension. Its fixed prompt has one line in place of the block. `"rules": false` in `tenantext/settings.json` of its Pi profile removes it.

Not verified: how well each model follows the block over a long session.

## The guard

Pi itself sends no provider request before the first prompt. The number in the footer at startup is a local estimate of the context, not money spent. But an extension can start a run with `pi.sendUserMessage` or `pi.sendMessage({triggerTurn: true})`. The guard stops or reports such a run:

| Event | Guard action |
| --- | --- |
| `input` with source `interactive` or `rpc` | Marks the session as started by a person |
| `input` with source `extension` before that | Blocked with `{ action: "handled" }`, a warning, and a session note |
| `agent_start` with no prior human input | Counted and warned. This is the only signal for `pi.sendMessage({ triggerTurn: true })`, which bypasses the `input` event, so the guard cannot block that way |
| `before_provider_request` before a human prompt | Counted and warned |

- The counts show in the footer status and in `/tenantext`. The guard blocks nothing after the first human prompt.
- A resumed session with a user message in its branch starts as passed. A prompt on the command line and print mode arrive as `interactive` input.
- `/tenantext guard off` stops both the block and the count for the session. An RPC host that drives Pi only through `sendUserMessage` of an extension, with no `rpc` prompt first, is blocked until it turns the guard off.

Observed with Pi 0.85.1. Not verified: the same events on the Pi version of the kit.

## The context report

`/tenantext context` prints a Markdown table:

| Row | Source |
| --- | --- |
| Core prompt + tool guidance | Pi's built-in prompt minus the parts below |
| Skills listing | Every skill visible to the model: name, description, path |
| Context files | `AGENTS.md` and other loaded context files, with the size of each file |
| Prompt guidelines, `--append-system-prompt` | As configured |
| Other extensions (last turn) | System prompt additions by extensions that load earlier, measured on the last turn |
| tenantext rules | The block of this extension |
| First request, actual input | Input tokens of the first reply in the session, as the provider reports them |

The estimates use 4 characters per token, as Pi does. The skills row uses the formatter of Pi, so it is exact in characters. The report also lists the five longest skill descriptions, which are the first thing to shorten. It reads the base prompt before the first turn: run `/reload` after a change of skills or tools.
