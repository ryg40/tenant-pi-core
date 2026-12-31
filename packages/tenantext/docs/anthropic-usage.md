# Anthropic usage

This meter shows how much of your Anthropic subscription is left, as a `Claude` row in [the operations footer](ops-footer.md#quota-rows). It works without settings when Pi has an `anthropic` login of a subscription.

The meter sends the access token of the login to Anthropic, and nothing else. It only reads: it renews no login and writes no login file. An API key has no such quota, so the meter does not use it.

## What you see

| Footer | Meaning |
| --- | --- |
| `Claude [7d 41%]`, short `CL` | 41% of the weekly limit is left. `opus`, `sonnet` and `fable` are weekly limits of one model |
| `⚠` in amber, `✗` in red | 25% or less, 10% or less is left. The chip shows when the limit renews |
| `Claude ✗ error` | With `mode: on`: no login, or a failed request |
| No row | No active login, `mode: off`, or a failed request without an earlier reading. `/anthropic-usage` shows the reason |

With `mode: auto`, the last good reading stays after a failed request, without an error, until one of its limits renews or it is 24 hours old. After two poll times, 2 hours by default, it gets the mark `stale`. The footer does not show the 5-hour limit and the plan.

## Commands

| Command | Effect |
| --- | --- |
| `/anthropic-usage`, `/anthropic-usage report`, `/anthropic-usage refresh` | Asks now, updates the footer, and shows all limits, also `5h`, the plan and the login in use |
| `/anthropic-usage help` | Shows the commands |

`/tenantext-doctor` sends the same request and adds one line, `anthropic`. The login of Pi names no plan.

## Settings

The file is optional: `~/.pi/agent/anthropic-usage/settings.json`, or `anthropic-usage/settings.json` in the folder of `PI_CODING_AGENT_DIR`, as in a kit profile. A file with a mistake counts as the defaults. Open sessions read a change at `/reload` or `/anthropic-usage`.

```json
{ "mode": "auto", "sources": ["pi"], "pollSeconds": 3600 }
```

| Key | Values |
| --- | --- |
| `mode` | `auto` (default). `on` shows failures too. `off` sends no request. The variable `TENANTEXT_ANTHROPIC_USAGE` wins over the file. Export it in the shell in which you start Pi |
| `sources` | [The logins](#which-login-it-uses) that the meter may use. Unknown names are ignored. In `tenant-pi-core`, a list with only `claude-code` turns the meter off |
| `pollSeconds` | 60 to 3600 (default 3600). The time between two requests, except after a turn and by command |

With a model of `anthropic`, the meter also asks after a finished turn, at most once a minute.

## Which login it uses

| Source | Login |
| --- | --- |
| `pi` | The `anthropic` login of Pi, only of the type `oauth` |

The meter tries the active logins of `sources` in this order. After HTTP 401 or 403 it tries the next one. Any other failure ends the try. A login is active when its token has no space or control character and its end is in the future. Pi renews its own login.

## For maintainers

The request is `GET https://api.anthropic.com/api/oauth/usage`, with a limit of 15 seconds and without redirects. The body of an error is not read.

| Header | Value |
| --- | --- |
| `Authorization` | `Bearer <OAuth access token>` |
| `anthropic-beta` | `oauth-2025-04-20` |
| `Accept` | `application/json` |

| Field of the response | Use |
| --- | --- |
| `five_hour`, `seven_day`, `seven_day_opus`, `seven_day_sonnet` | The windows `5h`, `7d`, `opus` and `sonnet`. `utilization` is the percent used, from 0 to 100, and `resets_at` the reset time |
| `limits` | Adds windows that are not there yet, with `percent` as the percent used |

- In `limits`, `kind` is `session` for `5h` and `weekly_all` for `7d`. An entry `weekly_scoped` takes the model name in `scope.model.display_name` as its label, in lower case.
- A window without a number is left out, and so is every other field. A response without a known window is no reading.
- The events are `tenantext:anthropic:status` and `tenantext:anthropic:refresh`. The snapshot holds the state, one of a fixed list of error texts such as `HTTP 401`, the source, the plan and the windows, never a token or a path. With `mode: auto`, its state is `unknown` after a failed request with an earlier reading.
- The footer accepts only the labels `7d`, `opus`, `sonnet` and `fable`, the source `pi` and the plans `free`, `pro`, `max`, `team` and `enterprise`.

The tests use an injected request and invented logins. The form of the response was seen in a live answer. The qualification of the kit loads the extension without a session. Not verified: a live request from Pi, the login of Pi as a source, and all values of the plan.
