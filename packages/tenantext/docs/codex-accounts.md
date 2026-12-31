# Codex accounts

`codex-accounts` shows the limits of several Codex logins and lets you use each one in Pi. The meter never refreshes a login, and the reports show no token or account ID.

These accounts are set up from the start:

| Account | Provider in Pi |
| --- | --- |
| Codex 1 | `openai-codex`, the built-in provider |
| Codex 2 | `openai-codex-2` |
| Codex 3 | `openai-codex-3` |

[`tenant-pi account`](accounts.md) signs in to one of the three and selects the one for new sessions.

Warning: if you have a separate package entry `extensions/openai-codex-2.ts`, remove it before you enable `codex-accounts`. Both register the same provider ID.

To read the limits, the meter sends the access token and the account ID of each login to the usage endpoint of Codex.

## Commands

| Command | Effect |
| --- | --- |
| `/codex-accounts`, `/codex-accounts limits` | Fetch and show the limits of all configured accounts |
| `/codex-accounts providers` | Show the provider IDs and the state of each login |
| `/codex-accounts routing` | Show the gateway configuration and the last reported route |
| `/codex-accounts help` | Show command help |

## Add an account

Without a settings file, Codex 2 and Codex 3 need only step 3, or [the account command](accounts.md).

1. Create `codex-accounts/settings.json` in the Pi agent directory of the profile, or add the new line when the file exists. This example adds a fourth account:

   ```json
   {
     "accounts": [
       { "provider": "openai-codex", "label": "Codex 1" },
       { "provider": "openai-codex-2", "label": "Codex 2" },
       { "provider": "openai-codex-3", "label": "Codex 3" },
       { "provider": "openai-codex-4", "label": "Codex 4" }
     ]
   }
   ```

2. Run `/reload`.
3. Run `/login` for the new provider, in a private browser profile for each account. Finish one login before you start the next, because Codex uses one local port for the answer of the browser.

The extension refuses a login or a refresh that belongs to another configured account.

## Read the logins of a gateway

When a gateway such as LiteLLM owns the Codex logins, Pi needs no login of its own for the meter.

Warning: a `tokenFile` gives Pi read access to a live OAuth access token, which the meter sends to Codex. Keep the file mode `0600` and owned by the Pi user.

In `codex-accounts/settings.json`, set `tokenFile` on each account to the login file of the gateway:

```json
{
  "accounts": [
    { "provider": "openai-codex", "label": "Codex 1", "tokenFile": "/path/to/gateway/state/codex1/auth.json" },
    { "provider": "openai-codex-2", "label": "Codex 2", "tokenFile": "/path/to/gateway/state/codex2/auth.json" }
  ]
}
```

- The meter ignores the Pi login of that account. It accepts the LiteLLM layout (`access_token`, `account_id`) and the Codex CLI layout (`tokens.access_token`, `tokens.account_id`).
- Pi never writes the file. The gateway refreshes its token when a request goes through it, so the token of an idle gateway can expire. Then the meter keeps the last good reading for up to 24 hours or until a window resets. After that, or for an unreadable file with no earlier reading, it shows an error chip.
- A missing file hides the meter of that account.

To send requests through the gateway, read [Codex routing](codex-routing.md). It has the variables, the models and the order of the accounts.

## What the footer shows

- **The limits.** Each account shows only the windows that its response reports, for example `5h` and `7d`. The label comes from the reported duration. The footer leaves out `5h`. The report has a Plan column: a plan outside the list of the kit shows `unrecognized`, and a missing plan `not reported`.
- **Hidden accounts.** Without a settings file, an account without a login stays hidden.
- **`no login`.** An account of the settings file without a login shows its label and `no login` in the dim style, with no alert. The same shows when its `tokenFile` has no `access_token` or `account_id`. An expired token is not this case.
- **Requests.** The meter asks when you run a command and when the footer asks for a refresh. It joins requests of the same time and keeps results for a short time. An expired login needs a refresh or a new login by its owner.
- `/tenantext-doctor fix` writes the settings file when it finds more logins than the file lists.

## The models of the accounts

The additional providers copy the Codex models of Pi at startup, so they follow an update of Pi. Each Codex provider leaves out the older versions `gpt-6-astra` and `gpt-6.2-astra`. Only `gpt-6.3-astra` stays.

The quota code is a Codex-only hard fork of `@latentminds/pi-quotas`. See [`THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md).
