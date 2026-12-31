# Design of AgentCore Memory for Pi

This page gives the maintainer the reasons behind the extension. [The guide](../../docs/guides/memory-agentcore.md) says what recall and propose do.

## The core does the work

`index.ts` takes `loadConfig` and `createCore` from `../agentcore-memory-core` and gives them to `runtime.mjs`. `runtime.mjs` connects two Pi events, `before_agent_start` and `session_shutdown`, and one tool to the core. It builds no namespace and sends no AWS request of its own. So each program that uses [the core](../agentcore-memory-core/README.md) has the same rules.

- **Tests can put in another core.** They need no network, no login and no AWS package.
- **Loading does almost nothing.** It reads the config, but no login. It sends nothing, and starts no process and no timer. The core makes its client at the first call.
- **It owns no memory files** and replaces no hook of OpenViking or LLM Wiki.
- **The start command chooses the config.** It sets `AGENTCORE_MEMORY_CONFIG_FILE` and removes an inherited `AGENTCORE_MEMORY_CONFIG`, because the core reads that one first. See [start and setup](../../docs/guides/memory-agentcore.md#start-and-setup).

## Recall

Each prompt that the user typed resolves the project once and asks the core for one recall. The project comes from the working directory and the environment of the Pi process.

A recall must never stop a turn. The core sends one request for each namespace and names each failed one in `failed`. An error before or after that becomes one fixed line in the log, and the turn goes on. A refused `AGENTCORE_PROJECT` is logged once in a session. The recall stops when the turn is canceled or Pi ends.

The core also writes the message: a heading, and one line of JSON for each record. The chat does not show it (`display: false`).

## Propose

The core shows the preview to the question of the tool. The answer is yes only when the preview is a proposal and `ctx.ui.confirm` returned `true`. Each other answer, an error or a missing dialog stops the write.

A refusal returns a fixed code of the core. An unknown error becomes `aws_failed`, and its text never goes back to the model, because it could hold data of the request. The tool runs one call at a time, so two questions never stand on the screen together.

## Shutdown

`session_shutdown` stops a recall that runs and closes the core. It waits at most one second, because a login that hangs must not hold up the end of Pi. After it, recall sends nothing, and the tool refuses with `disabled`.

The extension has no `turn_end` hook: it never captures a session.

## The submit script

`scripts/memory_submit.py` belongs to the owner and not to this extension. [Its guide](../../docs/guides/memory-submit.md) has the steps. These are the reasons:

- **All records are checked before the first request.** A paragraph that is too long is refused and not cut, because a cut inside it would have no review.
- **A record is known by its source URI and part number**, so a changed text stays the same record.
- **The ledger holds a batch before it goes out**, with its times. Each write replaces the private file as a whole. After an uncertain result, the script sends exactly the same batch again, a create with the same `clientToken`. The `requestIdentifier` of a record only finds it in the answer. No AWS document says that it stops a second write.
- **An update** uses the record id and `sourceNamespaces`. That API has no `requestIdentifier`.
- **Results are matched by identity**, not by their order. After a partial failure, the ids of the successes are saved, and the exit code says so.
- **One sender for each ledger.** A lock keeps a second one out. After a crash the lock can stay: remove it only when you know that no sender runs.
- **It never deletes a record in AWS.** A new namespace or fewer parts stop for the owner. It sends no expiry, and an update expects that the record still has none.

## Not verified

- The load of the core by its relative path in a kit profile.
- What [the live proof](../../docs/shared-memory-live-proof.md) lists as not verified. It did show recall, propose, and the refusals of IAM on the real store.
