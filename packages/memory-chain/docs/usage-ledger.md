# The usage ledger

The usage ledger shows the tokens that each memory system and each agent program used, with one row for each system and UTC day. It reads your session files on this computer and does not change them. The output has only numbers: no prompt, no memory text and no session ID.

Warning: `--out <file>` replaces a file that exists. It writes the rows there as JSON lines, with mode 0600.

With `--hindsight-url`, the command asks that server for its list of banks and for the numbers of each bank. The key in `HINDSIGHT_API_KEY` goes to the host and port of the address, not to a path in it, and with `http` without encryption. Put the variable in front of the command, or export it in the same shell.

Run the command from the root of the clone. Without dates, it shows today:

```sh
node packages/memory-chain/scripts/usage-report.mjs [--from YYYY-MM-DD] [--to YYYY-MM-DD] [--store <folder>] [--litellm-container <name>] [--hindsight-url <url>] [--out <file>]
```

The parts in `[ ]` are options.

## Where the numbers come from

| System | Source | Option |
| --- | --- | --- |
| `pi` | `~/.pi/agent/sessions`, the sessions of each profile, and the recall ledger of the OpenViking module | None |
| `openviking` | `.meta.json` of each session on the server: the tokens for making memories | `--store`: the folder with the accounts |
| `litellm`, `litellm-embeddings` | The table `LiteLLM_DailyUserSpend`, read only, without rows that have no successful call | `--litellm-container`: the database container. The command runs `docker exec` in it |
| `hindsight` | `/llm-requests/stats` of each bank | `--hindsight-url` |

## How to read the table

- **Five numbers.** Uncached input, cache write, cache read, visible output and reasoning have different prices. Do not add them.
- **`unknown`** means that the source does not say, or that the command could not read it. It never means 0. Hindsight and LiteLLM write 0 for a number that the provider does not report, so a 0 for cached or reasoning tokens shows as `unknown`.
- **`*`** marks a number that only some calls report. In the file, `partial` has the count of these calls.
- **`Input, no split`, `Output, no split`** have the tokens that a source reports only as a sum. No token stands in two columns.
- **`Calls`** counts each message one time, also in a copied session. For `openviking` it counts sessions, marked `†`, so compute no price for a call from it.
- **`Recalls`** counts the blocks with recalled memories. `On notices` are those at a message from a program, not from you: `<task-notification>` or `<herdr-task-notification>`. `Resources` are the recalled entries of the type `resources`. `-` for `pi` means that the recall ledger is missing.
- **A line below the table** counts files that were not read. The numbers of that system can then be too low.

Do not add the systems: a call of Pi through the LiteLLM gateway stands in `pi` and in `litellm`.

## Limits

- OpenViking has one sum for each session. The whole session counts on the day of its last commit, so the row of a past day can change.
- A row of LiteLLM can also hold failed calls. `rowsWithFailedCalls` in the file counts such rows.
- Hindsight reports 30 days at most and can delete its records earlier. An older day is `unknown`.
