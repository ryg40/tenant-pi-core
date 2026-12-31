# Maintain the memory chain

This page is for a person who changes the code of `packages/memory-chain`. [The package page](../README.md) is for users. The facts for users are in [the search reference](search-reference.md) and [the shadow run](shadow-run.md). Change the page with the code.

## The files

| File | Job |
| --- | --- |
| `index.ts`, `runtime.mjs` | The Pi extension: the tool `memory_find` and the start of the shadow run before a prompt |
| `src/find.mjs`, `src/next.mjs` | The search of `memory_find`, and its field `next`: one fixed sentence that depends on the result |
| `scripts/search.mjs`, `src/ondemand.mjs`, `src/stores-ondemand.mjs` | The command, its search and result, and its readers. The tool uses the reader of the wiki too |
| `src/decider-rank.mjs`, `src/decider-key.mjs`, `src/decider-key.d.mts` | The questions to the decision model, and the reader of the key. `packages/tenantext/owner-popup/decider.ts` uses this reader too |
| `pi-skills/memory-search/SKILL.md` | The Pi skill. The key `pi` of `package.json` names only this skill folder |
| `src/switch.mjs` | The switch file and the folders |
| `src/shadow.mjs`, `src/core.mjs`, `src/stores.mjs`, `src/record.mjs` | The shadow run: which prompts count, the run itself, its memories, its record |
| `src/gate.mjs`, `scripts/gate-report.mjs`, `src/gate-report.mjs` | The gate trial and its report |
| `scripts/replay.mjs`, `src/replay.mjs` | The replay |
| `scripts/usage-report.mjs`, `src/usage-report.mjs`, `src/usage-scan.mjs` | The usage ledger |
| `scripts/extraction-alarm.mjs`, `src/extraction-alarm.mjs`, `systemd/` | The extraction alarm |

## Rules for the code

- **The place.** The package imports `../openviking-pi/shared/` by a relative path, so it works only in the clone. `src/switch.mjs` and `src/record.mjs` import nothing from there, and `runtime.mjs` loads the shadow run only with the switch on. So a missing helper breaks nothing while it is off.
- **No harness in the core.** `src/core.mjs`, `src/find.mjs` and `src/decider-rank.mjs` import nothing of Pi or of `packages/tenantext`.
- **The scope.** Only the command sets `scope: "on-demand"` in `runChain`. The shadow run must never set it: that would remove the limit to the project.
- **The tool names** `openviking_find`, `memory_search` and `wiki_recall` are fixed words in `src/find.mjs`. A name never comes from a hit, a title or the decision model. IDs stay in the process: the decision model sees `c1`, `c2` and so on, and only known keys of its answer count.
- **The core text.** The five `promptGuidelines` of the tool say when to search. Keep them the same in meaning as the Pi skill.
- **`openviking_find`** gets no `target_uri` from the tool. The tool cuts an OpenViking answer before the last hit that starts inside 6,000 characters, so it reads no half hit. A first hit that is longer stays, with a shorter text.
- **A memory is unavailable** in the tool when its tool is not active, gives an error or an unknown text, claims hits that do not parse, or takes over 15 seconds. The hits before a parser error stay. A clear "no hits" is an answer.

## The ranker

`rankWithDecider(query, candidates, options)` returns `{ ranked, fallback, reason }`, with `order` for a ranked answer. It never throws for a missing or bad answer.

- It sends one `POST /v1/systemone` with one `choice` question and the option `none`, to the model `pplx-decider-flash-v1.3-Q4_K_M`. `options.baseUrl` sets another loopback address. An option can only shorten a time limit.
- It takes 20 candidates, or up to 32 with `maxCandidates`. The two searches ask for 32, because a hit at a late place of one memory can be the best. 32 took about 100 milliseconds more than 20.
- `options.apiKey` comes before the key file. An empty text means no key.
- A ranker of `runChain` declares its time in `reserveMs`, and the memories get the rest. One without a valid number counts as failed, and the run gives links. The shadow run and the replay use `testRanker`, which sorts by the score and needs no time. `createDeciderRanker({ query })` is a ranker with the decision model for this place, with 900 milliseconds.

The gate uses `askNoul` in the same file: up to two health checks of 150 milliseconds, the second only after a timeout, and 400 milliseconds for the question. In a measurement, a text around the prompt made its answers worse, and a prompt of about 20,000 characters gave HTTP 500.

## The request to OpenViking

The shadow run sends the score limit of the live recall and the headers of `OPENVIKING_EXTRA_HEADERS`, with `peer_scope: "actor"`. It sends no `session_id`: with one, the server starts a query expansion of up to 5 seconds, longer than the 2 seconds of the run. The command sends the same request without `peer_scope`, and takes the actor header out of the extra headers. It follows no redirect.

The command waits 6 seconds because a busy computer needs them: with 2 seconds, the wiki was late in each of 17 searches.

## Test a change

```sh
cd packages/memory-chain && npm test
```

The tests need Node 24, but no npm package and no network. They use a home folder of their own, and a false OpenViking server and decision model on this computer.

## How often the models search

Compare with these numbers after a change of the core text. Each model got 17 questions about earlier work, one session each, without a hint to search. A second run differs by about one.

| Program and model | Searched, before and with the core text | Right answers, before and with it |
| --- | --- | --- |
| Pi 1.8.0, DeepSeek V4.1 Flash, `high` | 2, 8 | 13, 13 |
| Pi 1.8.0, GPT-6 Luna, `xhigh` | 4, 11 | 9, 9 |

- In Pi, questions without a link to earlier work started no search, nor did 5 simple questions about the files of the working folder. 5 harder ones started 4 searches, against 2 before.
- Not each model makes the search its first call, as the core text asks. The rule of the LLM Wiki extension, "Use wiki_recall at the START of every task", stays in the prompt.

## Not verified

- A live Pi session with the shadow run on, with its gate, or with two questions to the decision model at the same moment.
- A live Pi session of a profile that `install.sh --with memory-search` made. A Codex model with the core text.
- `createDeciderRanker` in `runChain` with the real decision model, and this model under load from the owner popup.
- The preview form of `wiki_recall` against a real answer. A line `---` in a preview ends the text there, and a ` — ` in a path is read as its end.
- The link of the gate report with the files of a whole trial. It was checked on one session file of Pi.
