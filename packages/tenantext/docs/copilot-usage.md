# Copilot usage

`extensions/copilot-usage/` meters GitHub Copilot quota in the operations footer. It works without settings on any machine that already uses Copilot.

Example quota chip: `Copilot premium 83%`. The footer places it after any Codex account chips.

## Request

`GET https://api.<domain>/copilot_internal/user` with `Authorization: token <GitHub OAuth token>`. The domain is `github.com` unless the credential or [the settings](#settings) name a GitHub Enterprise domain. Copilot editors call the same endpoint. The request is read-only, times out after 10 seconds, and follows no redirects.

| Response field | Meter |
| --- | --- |
| `quota_snapshots.premium_interactions` | `premium` window (paid plans) |
| `quota_snapshots.chat`, `.completions` | `chat` and `compl` windows when they are limited (free plan) |
| `limited_user_quotas` against `monthly_quotas` | Older free-plan shape, same windows |
| `quota_reset_date_utc`, `quota_reset_date` | Reset time for every window |
| `copilot_plan`, `access_type_sku` | Plan label in the report (`free` for a `free_limited_copilot` SKU) |

Buckets with `unlimited: true` or without an entitlement are dropped. GitHub sends `has_quota: false` also when the allowance is used up, so a bucket with an entitlement and a percentage or a remainder shows then too, at 0%. The used count can be above the entitlement. With no bucket to show, the footer has no Copilot group, and `/copilot-usage` says whether every quota is unlimited or GitHub reported no quota.

## When the meter turns on

In `auto` mode (the default) the meter probes nothing until Pi has a Copilot provider configured. Any one of these counts:

| Signal | Where |
| --- | --- |
| Pi login | A `github-copilot` entry in Pi's `auth.json` (`/login github-copilot`) |
| Pi variable | `COPILOT_GITHUB_TOKEN`, the variable Pi's `github-copilot` provider reads |
| Pi settings | `defaultProvider: "github-copilot"`, or an `enabledModels` entry that starts with `github-copilot/` |

A general GitHub token never counts: every GitHub account carries free-tier Copilot, so `GH_TOKEN`, `GITHUB_TOKEN`, or a `gh` login alone would show a meter for a Copilot that is not in use. Those tokens serve only as fallback credentials once a provider is configured. `mode: on` skips the check.

## Credential sources

| Order | Source id | Where |
| --- | --- | --- |
| 1 | `pi` | Pi's `github-copilot` OAuth login in `auth.json`. Pi keeps the GitHub token in `refresh`; the meter uses that token, never the Copilot session token |
| 2 | `env` | `COPILOT_GITHUB_TOKEN`, then `GH_TOKEN`, then `GITHUB_TOKEN`. Each goes only to [its own host](#a-token-variable-for-another-host) |
| 3 | `editor` | `$XDG_CONFIG_HOME/github-copilot/` or `~/.config/github-copilot/` `apps.json` and `hosts.json` (`%LOCALAPPDATA%` on Windows) |
| 4 | `copilot-cli` | `$COPILOT_HOME/config.json` or `~/.copilot/config.json`, token-named keys only |
| 5 | `gh` | `gh auth token --hostname <domain>`, from `PATH`, `/opt/homebrew/bin`, `/usr/local/bin`, or `/usr/bin` |

Only strings shaped like GitHub tokens (`gho_`, `ghu_`, `ghp_`, `github_pat_`) count. The meter tries each candidate in order. HTTP 401, 403, or 404 moves to the next one. A network failure stops the walk, because the next token fails the same way. The last accepted token goes first, as long as the meter finds it again for the same host.

## States

| State | Footer |
| --- | --- |
| A source is accepted | `Copilot premium 83%` chip after the Codex accounts |
| No Copilot provider configured in Pi (`mode: auto`), or `mode: off`, or a settings file that a new meter cannot read | Nothing, and no request |
| Provider configured (or `mode: on`), but no source is found or every source is refused | `Copilot ✗ error` |
| Premium at 25% or less / 10% or less | Amber `⚠` / red `✗` chip with its reset time |

## Refresh

The footer asks for a refresh on its health poll. The meter answers at most once per `pollSeconds` (default 300). When the active model's provider is `github-copilot`, a settled turn refreshes after 60 seconds, because premium requests are spent per request.

## Settings

Optional file: `~/.pi/agent/copilot-usage/settings.json` (or under `PI_CODING_AGENT_DIR`).

```json
{ "mode": "auto", "sources": ["pi", "env", "editor", "copilot-cli", "gh"], "domain": "github.com", "pollSeconds": 300 }
```

| Key | Values |
| --- | --- |
| `mode` | `auto` (default: only with a Copilot provider in Pi), `on` (probe every source), `off`. `TENANTEXT_COPILOT_USAGE` overrides it |
| `sources` | Any subset, in any order of preference; unknown ids are ignored |
| `domain` | A GitHub Enterprise domain such as `acme.ghe.com`. It alone sends no token of a variable there |
| `tokenHosts` | The host of the token in a variable, for example `{ "GH_TOKEN": "acme.ghe.com" }`. Without an entry: `github.com` |
| `pollSeconds` | 60 to 3600 |

`/tenantext-doctor fix` writes this file with the working source first.

The meter reads the file again directly before each request. After a change of `mode`, `sources`, `domain` or `tokenHosts`, a search that still runs sends nothing more, and its answer does not count. A change of `pollSeconds` stops no search.

Without a file, the defaults apply. When the file is there but cannot be read or parsed, for example half written, a meter that already runs keeps the last settings that it read. A link with no target counts as such a file, also when it stands in place of a parent folder. A meter that starts then sends no login. `/copilot-usage` and `/tenantext-doctor` name this cause, and the footer shows no Copilot row. With `TENANTEXT_COPILOT_USAGE=off`, both say only that the meter is off.

### A token variable for another host

A variable does not say which host its token belongs to, so the meter takes `github.com`. The setting `domain` wins over `GH_HOST`. When the one that counts names another host, the meter does not send the token of `COPILOT_GITHUB_TOKEN`, `GH_TOKEN` or `GITHUB_TOKEN`. `/copilot-usage`, `/tenantext-doctor` and the report of the footer then show one line for each variable. It starts with `Not sent to` and names the setting.

Only if the token of this variable belongs to that host, name the variable in the settings. Two variables can hold tokens of two hosts:

```json
{ "tokenHosts": { "GH_TOKEN": "acme.ghe.com" } }
```

A Pi login with an enterprise address, a login of an editor plugin and the login of `gh` for that host need no such entry. The meter hides a variable that it may not send from `gh`, because `gh auth token` answers with it before its own login.

## Privacy

Tokens stay inside the Authorization header. The bus snapshot, the footer, `/copilot-usage`, and the doctor name the source id and the file or variable name, never the value. The login name and organization list in the response are not read.
