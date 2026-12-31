# What the footer and the quota meters read, send and keep

The quota meters send a login token to the provider of that login and show how much of your plan is left. The footer shows their numbers and some states of your computer. Every install loads these parts. [The privacy guide](privacy.md) has the other components. `<profile>` is the folder of your Pi profile.

Each report of `/codex-accounts`, `/copilot-usage`, `/anthropic-usage` and `/tenantext-doctor` stays in the saved session of Pi. It does not go to the model.

## Switch the meters off

A meter asks as soon as a session with a login starts, also with a login of another program that it finds. So write these settings before the first start. Make the folder when it is absent. In a file that exists, change only the named keys.

- **Copilot and Anthropic:** `{"mode": "off"}` in `<profile>/copilot-usage/settings.json` and `<profile>/anthropic-usage/settings.json`. For one shell, run `export TENANTEXT_COPILOT_USAGE=off TENANTEXT_ANTHROPIC_USAGE=off` there before you start Pi in it. The variables win over the files.
- **Google:** `{"enabled": false}` in `<profile>/google-ultra-usage/settings.json`.
- **OpenRouter:** `{"openrouterUsage": "off"}` in `<profile>/ops-footer/settings.json`. Pi itself still sends the key at each start, unless you use [`--offline`](privacy.md#what-leaves-your-computer).
- **`okknow`:** only `"enabled": false` in the same file stops it, with the whole footer except [the next move](#context-meter).
- **Codex:** it has no such setting. Start Pi without a Codex login, run `/resources`, and switch `codex-accounts` off. You can then log in with Codex. Pi without this part knows only one Codex login, not a second or third one.

In a running Pi, `/resources` switches off each part on this page. `/tenantext-doctor` does not look at that switch: it still sends the Copilot and Anthropic requests, unless their mode is `off`.

`/ops-footer off` stops the requests of the footer, except [the next move](#context-meter), and its Codex and Google polls, only for this session. The Copilot and Anthropic meters also ask without the footer: at the start of a session, and after a run with a model of that provider.

## codex-accounts

- **Reads:** the Codex logins of Pi (`openai-codex` and `openai-codex-N`), and each `tokenFile` that you name in `<profile>/codex-accounts/settings.json`, for example the login file of a gateway.
- **Sends:** the access token and the account ID of each login in a GET request to `https://chatgpt.com/backend-api/wham/usage`. It asks when the footer polls, by default once a minute in each open session, and when you run `/codex-accounts`. With `TENANTEXT_LITELLM_BASE_URL` and a gateway key, Pi can also send your model requests to [that gateway](../../packages/tenantext/docs/codex-routing.md).
- **Keeps:** percentages, reset times and plan names in `~/.cache/claude-pi-footer/codex-usage.json`, only for the default profile. The file holds no token.

## copilot-usage

- **Reads:** the GitHub logins of this computer, in this order: the login of Pi, `COPILOT_GITHUB_TOKEN`, `GH_TOKEN`, `GITHUB_TOKEN`, `apps.json` and `hosts.json` of the editor plugins, `config.json` of the Copilot CLI, and the output of `gh auth token`. `XDG_CONFIG_HOME`, `COPILOT_HOME`, the Windows variable `LOCALAPPDATA` and the settings of the profile say where to look.
- **When:** with `auto`, the default, one of these is enough: a Copilot login of Pi, the variable `COPILOT_GITHUB_TOKEN`, or a `github-copilot` model as the default or an enabled model of Pi. With `on`, it always asks.
- **Sends:** one token after the other in GET requests to `https://api.<host>/copilot_internal/user`, until one succeeds. Only an answer 401, 403 or 404 leads to the next token. `<host>` is the one saved with the login, else `domain` in the settings of the meter, else `github.com`. The token of a variable goes only to `github.com`, or to the host that `tokenHosts` in these settings names for this variable. When `domain`, or without `domain` the variable `GH_HOST`, names another host, the meter does not send it and [says so](../../packages/tenantext/docs/copilot-usage.md#a-token-variable-for-another-host).
- **Keeps:** no file. The token of the last good request stays in memory. The meter sends it first when it finds the same token for the same host again, and never when it does not. The token leaves the memory when a search ends with no good answer, when the mode is `off`, or when Pi ends.
- **Switch off:** the mode `off`. In a running Pi, a changed settings file counts from the next request on. While the file is there but cannot be read or parsed, a running meter keeps the last settings that it read, and a meter that starts sends nothing. The variable `TENANTEXT_COPILOT_USAGE` wins over the file.

Warning: with `domain` set, a login without a saved host goes to that host, also when it belongs to `github.com`. That can be the login of Pi or a token of the Copilot CLI.

## google-ultra-usage

- **Reads:** the `google-ai-ultra` login of Pi.
- **Sends:** its access token in a GET request to `https://generativelanguage.googleapis.com/v1alpha:getUsagePerUserQuota`. The footers of all sessions with the same login share one request in five minutes. Without a cache that it can write, each session has this limit for itself. `/usage` asks at once.
- **Keeps:** times, the percentage left and the shares of the models in [a private cache file](../../packages/tenantext/docs/google-ultra-usage.md#requests). Pi can refresh the login and save it in the profile.
- **Limits:** Google does not say whether the plan allows such a display; see [the warning of the meter](../../packages/tenantext/docs/google-ultra-usage.md).

## anthropic-usage

- **Reads:** the `anthropic` OAuth login of Pi, and settings in the profile and your home folder.
- **Sends:** an active token in a GET request to `https://api.anthropic.com/api/oauth/usage`. With the mode `off`, it sends nothing.
- **Keeps:** no login and no token in a file. Between two requests it can hold the last token in memory. It refreshes no login.

## context-meter

- **Reads:** the messages of the session, to count tokens.
- **Sends:** nothing until you set `nextMoveUrl`. Then this part or [the footer](#ops-footer) sends one POST to that address after a run of the agent, also without the terminal interface. The request holds the used context in percent, the number of turns, whether the last tool failed, and the last 300 characters of your trimmed last message, with each run of white space as one space. The variable that `nextMoveKeyEnv` names gives [the bearer key](../packages.md#decision-server-credential).
- **Keeps:** its settings, `<profile>/context-meter/settings.json`.
- **Switch off:** for both parts, leave `nextMoveUrl` empty before you start Pi, or run `/tenantext-decisions off`, which the profile keeps. Another running session goes on until its next start. `/context-meter off`, `/ops-footer off` and `"enabled": false` do not stop these requests, and `/resources` does only when both parts are off: one part alone still asks.

## ops-footer

The footer runs only in the terminal interface, except its next move.

- **Reads:** Git in the working folder, and the numbers of the meters, not their login files. With OpenViking, it reads the state file of [the extraction alarm](../../packages/memory-chain/README.md#the-extraction-alarm).
- **Sends:**
  - **Next move.** With `nextMoveUrl`, [the request of `context-meter`](#context-meter). The two parts share it: one for each run.
  - **Health.** A GET request without a login to each health address that you set in `OPS_FOOTER_OK_HEALTH_URL`, `OPS_FOOTER_OV_HEALTH_URL` or `healthUrls` of its settings.
  - **`okknow`.** When the command `okknow` is on `PATH` or in `~/.local/bin`, it runs `okknow --json doctor` at most once in 5 minutes in each session. `okknow` sends your user name and password to its own server only. The footer keeps only one word, the state.
  - **OpenRouter.** With `"openrouterUsage": "auto"` and a key, it sends the key in `GET https://openrouter.ai/api/v1/key` and `GET https://openrouter.ai/api/v1/credits`. All Pi sessions with the same key share one such pair in 5 minutes, or an earlier one when the limit has just reset. The shared file holds one key, so sessions with different keys can ask more often. The key is `OPENROUTER_API_KEY`, else the one of the Pi provider `openrouter`, only when all models of that provider go to `openrouter.ai`. [Pi itself](privacy.md#what-leaves-your-computer) also sends the key.
    The default is `off` in `tenant-pi-core`.
  - **`servr`.** When the command `servr` is in one of these places, it runs `servr --json status` at most once a minute. That asks only the server on this computer.
- **Keeps:** `settings.json` and `settings.example.jsonc` in `<profile>/ops-footer/`, and the OpenRouter numbers in `~/.cache/claude-pi-footer/openrouter-usage.json`: times, limit, spend, reset, balance and 16 digits of a SHA-256 of the key, never the key.
- **Switch off:** in its settings, `"enabled": false`, `"openrouterUsage": "off"` or `"showServr": false`, or empty health addresses.

## doctor

It runs only when you start it, with `/tenantext-doctor` or in a shell.

- **Reads:** `<profile>/auth.json`, the Codex token files, and the login sources of the Copilot and Anthropic meters. It reads the settings of the profile and of the project, and the OpenViking configuration when the wiki has embeddings.
- **Sends:** the requests of the Copilot and Anthropic meters, by the rules of these meters, also when their extension is off. It checks the Google login only on this computer.
- **Keeps:** without `fix`, only its report in the session. `fix` writes settings of the meters and first copies an existing file to `<file>.bak`. In a shell, it can also add the package to `settings.json`, and replace the entries of the Pi packages below `node_modules/@earendil-works` of the package with links.
- **Limits:** without `PI_CODING_AGENT_DIR`, the shell form works on the live profile `~/.pi/agent`.
