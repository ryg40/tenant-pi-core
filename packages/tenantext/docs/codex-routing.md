# Codex routing

Pi can send your Codex requests in two ways: directly with one of your own logins, or through a LiteLLM gateway that chooses between several accounts.

## Route choices

The provider of the selected model decides the route. When a request goes the wrong way, change the model with `/model` in Pi. For new sessions, [set the default model](../../../docs/guides/providers.md#select-a-model).

| Provider and model in Pi | Login | Who chooses the account |
| --- | --- | --- |
| `openai-codex` | Your Pi login of Codex 1 | You |
| `openai-codex-2` | Your Pi login of Codex 2 | You |
| `openai-codex-3` | Your Pi login of Codex 3 | You |
| `litellm-codex/codex-auto/<name>` | The key of the gateway | The gateway |

- **A direct account.** [`tenant-pi account use codex 2`](accounts.md#select-an-account) makes Codex 2 the default of new sessions, but only when the default is a direct account now. It leaves a gateway default as it is.
- **One fixed account of the gateway.** A gateway can also have the routes `codex1/<model>`, `codex2/<model>` and, with three accounts, `codex3/<model>`. The kit adds no models for them: [register a provider of your own](../../../docs/guides/models-json.md#the-registration-file).

The gateway has its own logins. They need not be the accounts of your Pi logins, and each side renews its own.

## Set up the gateway

The gateway gets the whole conversation of each request, also its summary after a compaction, and the ID of the Pi session. It sends them on to Codex.

Warning: do not put the gateway key into a file that Git tracks, into the arguments of a command, or into a message to an agent.

Warning: do not copy the OAuth refresh tokens of Pi into the token folders of LiteLLM.

1. In the shell in which you start Pi, export the address of your gateway and its key. Replace the example address, and keep the API prefix, usually `/v1`. The second line waits for the key and does not show it. Paste it and press Enter:

   ```sh
   export TENANTEXT_LITELLM_BASE_URL=https://gateway.example.test/v1
   read -rs TENANTEXT_LITELLM_API_KEY && export TENANTEXT_LITELLM_API_KEY
   ```

   A Pi API key that you saved for `litellm-codex` can replace the second variable. The address always comes from the variable. A desktop launcher or a service [does not always read your shell](../../../INSTALL.md#connect-a-provider).
2. Start Pi in this shell. After you save a Pi key in a running session, run `/reload`.
3. Run `/codex-accounts routing`. `Gateway disabled` means that a value is missing or not valid, or that the model list of Pi is too old.
4. Choose a model of `litellm-codex` with `/model`:

   | Model | Codex model |
   | --- | --- |
   | `codex-auto/luna` | `gpt-6-luna` |
   | `codex-auto/sol` | `gpt-6.2-sol` |
   | `codex-auto/astra` | `gpt-6.3-astra` |
   | `codex-auto/terra` | `gpt-6.1-terra` |

The address needs HTTPS, except for a loopback address such as `http://127.0.0.1:4000/v1`. It holds no user name, query, fragment, space or backslash. A wrong value turns off only the gateway. The direct accounts stay.

## Which account the gateway takes

This is the order of the default gateway routes. Your gateway can have another policy, also for the time after a reset.

| Accounts | Order for `codex-auto/*` |
| --- | --- |
| Three | 3, then 2, then 1 |
| Two | 2, then 1 |

The gateway can take the next account when one reports its limit or HTTP 429, but only before the first bytes of the answer reach Pi. After a login error or an answer that breaks off, it does not change the account. When every account is at its limit, the request fails.

## Local status

`/codex-accounts routing` shows what Pi knows about the route, without a model call:

- **Last response account.** The account of the last answer, not a promise for the next one. It stays `unknown` with the default routes, because only a quota router in front of the account proxies names it. Not verified: a live request that shows it.
- **Preferred account.** `not set` while the gateway is off, and until you name the account that your gateway prefers. This changes only the report, not the choice of the gateway. Add the line `preferredAccount` to `codex-accounts/settings.json` in the Pi agent folder. The file must list [all accounts that you use](codex-accounts.md#add-an-account):

  ```json
  {
    "accounts": [
      { "provider": "openai-codex", "label": "Codex 1" },
      { "provider": "openai-codex-2", "label": "Codex 2" }
    ],
    "preferredAccount": "codex1"
  }
  ```

  The value has the form `codexN`. Another value stops the extension with an error. Run `/reload` after each change.
- **Blocked-until time and quota cache.** Always `unknown`, because the gateway has no status address that the kit could check.

[Codex accounts](codex-accounts.md) shows the limits of your direct accounts.

[The gateway reference](codex-routing-reference.md) has the error messages, the prices and the model limits.
