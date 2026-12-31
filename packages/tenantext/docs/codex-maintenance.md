# Maintain the Codex extension

This page is about `extensions/codex-accounts/` and its events. Users read [Codex accounts](codex-accounts.md) and [Codex routing](codex-routing.md).

## The gateway request

The wrapper in `routing.ts` runs after the request hooks of Pi:

- It puts back the complete message list, the model ID and the streaming mode. A sampling override cannot change them.
- It removes `previous_response_id` and `conversation` at the top level, not the same words in tool arguments or messages.
- It throws away the body of a refused request without reading it, and stops a redirect. An HTTP failure status wins over the markers of an interrupted stream, `MidStreamFallbackError` and `Response payload is not completed`.
- Its messages keep the status number, because Pi decides about a retry from the text. The message of an interrupted stream leads to no retry.
- It does not touch other providers or the global `fetch`. Pi reads a saved key when it sends the request, and the extension copies it nowhere.

**The session ID.** The provider sends the Pi session ID as `extra_body.litellm_session_id`. For an `openai/` route, LiteLLM passes the keys of `extra_body` on as keys of the body, without `model` (read in the source of 1.103.0, 1.108.5 and 1.109.1). The account proxy makes the header `session_id` from it, which selects the server of the prompt cache. The same key at the top level stays in the gateway. Without an ID, an account proxy with a session hook makes one from the model, the system and developer messages, and the first user message. Two conversations with the same start then share it. Not verified: the Pi ID in the log of an account proxy.

**The account name.** The hook `after_provider_response` accepts only `codexN`. It reads `llm_provider-x-codex-account` first, the name that LiteLLM gives to the header of the router (read in the source of 1.109.1), then `X-Codex-Account` of a direct connection. The extension does not ask the private status address of the router.

**The models.** The extension replaces the provider `openai-codex` with the same one without `gpt-6-astra` and `gpt-6.2-astra`, and the other account providers leave them out too. The full list of Pi keeps both, so the gateway can still copy GPT-6 Astra.

**The sources of the prices.** Sol 6.2 and Astra: the OpenAI pages of Sol 6.2 and Astra 6.2 for input, output and cache reads (18 November 2026), and the OpenRouter listing for cache writes and the prices above 272,000 tokens. Pi 1.12.0 lists the same prices for Astra 6.3. Terra: [its OpenAI page](https://developers.openai.com/api/docs/models/gpt-6.1-terra) (26 October 2026), with the 30-minute price for cache writes. Luna: the GPT-6 list of Pi. Not verified: the present API price of Luna.

## The quota collector

The collector reads saved access tokens that are not expired, or the `tokenFile` of an account in place of its Pi login. It renews no login and writes no login file.

- **Windows.** It publishes only the windows of the response, the shortest first. `limit_window_seconds` gives the label, for example `5h`, `7d`, `1d` or `90m`. The names `primary_window` and `secondary_window` say nothing about the time. Without a valid time, the label is `window`. The response `prolite` with only 604,800 seconds was seen, and gives `7d`.
- **Plan.** `plan_type` becomes `free`, `go`, `plus`, `pro`, `pro_lite`, `team`, `business`, `enterprise`, `edu` or `unknown`. The text of the server goes nowhere. Without a plan, or after a failure, the field is absent. The plan changes no window.
- **Failures.** For an expired token, HTTP 401 or an unreadable token file, the account keeps its last good plan and windows with the state `unknown`, for up to 24 hours or until a window resets. Every other failure, such as a network error, shows at once. `no login` clears the windows. A missing or broken number shows as unavailable, not as an unused limit.
- **A meter that is off** keeps its last good windows under the same limits. A new collection does not make them younger.

### The shared cache

The default Pi profile saves each finished collection in `~/.cache/claude-pi-footer/codex-usage.json`, when it uses the default cache folder. That profile is the first of `tenant-pi`, `tenant-pi-full` and `main` in `~/.pi/profiles`. Other Pi profiles do not write the file.

- The writers lock the folder only to record a start, a reading or a removal. They compare the start times for each provider: a late reading can change another provider, but not undo a newer reading or a logout.
- The cache keeps the last open start of each provider, so a confirmed logout can block a late answer even before the first reading. An open start or a removal alone is no new reading.

### Subscription period end

For an account with a `tokenFile`, each collection and each throttled refresh reads the end of the paid period from that file. A file of LiteLLM and a Codex CLI file with `tokens` both work.

The collector decodes the saved `id_token` in memory and reads three claims below `https://api.openai.com/auth`: `chatgpt_account_id`, `chatgpt_subscription_active_until` and `chatgpt_subscription_last_checked`. It does not check the signature and asks no billing service. It never takes the date from another value, such as a token expiry or a limit reset.

The field `subscription` has only `periodEndsAt`, `providerCheckedAt` when it is known, `collectedAt`, `source` and `state`: `cached`, `stale`, `past` or `unavailable`. No token, claim, identity or file error goes into it. These cases give `unavailable` and no date:

- The file is over 64 KiB, or the `id_token` is over 16 KiB or has not three parts.
- The claims are deeper than eight levels, or the end is missing.
- The end has no time zone or is no real date.
- The check of the provider is more than five minutes in the future.
- The file has no `account_id`, or `chatgpt_account_id` names another account or is missing.

The date comes only from the present file. An expired access token does not remove it. An account with `no login` or without a `tokenFile` has no such field.

## Status bus

| Export | Event name |
| --- | --- |
| `CODEX_STATUS_EVENT` | `tenantext:codex:status` |
| `CODEX_REFRESH_EVENT` | `tenantext:codex:refresh` |

`status.ts` exports the type `CodexStatusSnapshot`, which you can import without the provider. A refresh event carries no secret.

| Limit | Value |
| --- | ---: |
| A new request gets the last result, except `/codex-accounts limits` | For 30 seconds |
| A snapshot counts as fresh | For 120 seconds |
| One request to the usage address | 15 seconds |
| A whole collection | 16 seconds |

Requests at the same time share one collection. The 30 seconds are shorter than the default poll time of the footer, 60 seconds, so a poll usually gets a new reading. A request before `session_start` goes out when the session starts. The extension polls nothing by itself, and its drawing sends nothing. The end of the session removes the listener and stops a collection.

## Checks

- Import the stream function from `@earendil-works/pi-ai/compat`. The Node loader of extensions leads the package root to `compat.js`, so `api/openai-completions` can fail there while the bundled Pi still works. `test/codex-loader.test.ts` checks this with the real loader and a model name with a slash and `:xhigh`.
- Register one copy of the package: `pi list` shows one Tenantext source. Run `/reload` in open sessions after a change.

The tests use the real serializer, stream parser and retry helper of Pi with simulated answers.

With LiteLLM 1.101.0, a streamed tool answer can report `stop` in place of `toolUse`. The gateway must map a finished answer with tool calls to `finish_reason: "tool_calls"`.

Not verified: a recovery from a real 503, a streamed tool call through every gateway version, a tool request without a stream, and a live request for each model.
