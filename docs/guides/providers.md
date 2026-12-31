# Connect a model provider

These steps connect one installed Pi profile to a model provider. Pi reaches each provider directly, with no gateway. Do the part of your provider, then [check the connection](#verify).

| Provider | What it is | How you connect |
| --- | --- | --- |
| [GitHub Copilot](#github-copilot) | The models of a GitHub Copilot plan, from several model makers | Log in inside Pi |
| [Google AI Ultra](#google-ai-ultra) | The Gemini models of a Google AI Ultra plan | Log in inside Pi |
| [Codex](#codex) | The hosted Codex models of a ChatGPT plan | Log in inside Pi |
| [A server of your own](#a-server-of-your-own) | llama-swap, vLLM or another server with an OpenAI-compatible API | Write its address into `models.json` |

For the Tenantext gateway, see [Connect a provider](../../INSTALL.md#connect-a-provider).

`<profile>` is the folder of your Pi profile. The commands use the profile `main`: `"$HOME/.local/bin/main"` is its launcher. For another profile, put its name in place of `main` in each command: in the launcher path and in the folder `$HOME/.pi/profiles/main`. For a profile of `--shell none`, use the command of [start without a launcher](../../INSTALL.md#start-without-a-launcher) in place of the launcher path. Plain `pi` starts the default profile.

## Before you start

- Each login belongs to one profile. Log in again in each profile, and copy no `auth.json` between profiles.
- `/logout` removes a login from this profile only.
- Write no key into a file. Name the variable that holds it.
- Keep the address and the model name of a private server out of the clone of the kit. The examples here are not real.
- `/login` needs an interactive session. Print mode (`-p`) cannot log in.

The kit writes no credential. The installer does not read, write or copy `<profile>/auth.json`, where Pi stores each login. [Component reads](privacy.md#component-reads-requests-and-writes) says which parts of the kit read an entry of that file.

## GitHub Copilot

The quota meter of the kit is on in a new profile. It sends a GitHub token to GitHub, read-only: from the login on, and also without a login at each start of Pi when `COPILOT_GITHUB_TOKEN` is set or the Pi settings name a Copilot model. If you do not agree to that, run `export TENANTEXT_COPILOT_USAGE=off` directly before the start line, in the same new shell in which you then start Pi. Then switch `copilot-usage` off with `/resources` before you log in, because the variable counts only for that shell. See [Copilot usage](../../packages/tenantext/docs/copilot-usage.md).

1. Start the profile with the start line of [the first start](../../INSTALL.md#first-start).
2. Type this in Pi:

   ```text
   /login github-copilot
   ```

   `/login` with no provider name shows a list. Choose **Sign in with an account**, then **GitHub Copilot**.
3. Pi asks for a GitHub Enterprise domain. Leave it empty for `github.com`.
4. Pi shows a code and an address on GitHub. Open the address in a browser on any machine, sign in to the GitHub account that has the Copilot plan, and enter the code.
5. Pi reads the models of your plan. When a model has no policy in your plan yet, Pi turns it on and shows "Enabling models...".
6. [Select a model](#select-a-model). Its provider name is `github-copilot`.

Pi also takes the token from the variable `COPILOT_GITHUB_TOKEN` when you set it. `/copilot-usage` shows the plan, the limits and the source of the token. With `ops-footer` on, the footer shows a chip such as `Copilot premium 83%`. The chip turns amber at 25% or less and red at 10% or less.

The herdr skill can start agents with Copilot models: the keys `copilot/<id>` of [the role set](../../packages/tenantext/docs/role-set.md#the-model-keys).

## Google AI Ultra

Warning: requests on the plan follow the terms of Google for unpaid services. Google can log and review prompts, code context, tool calls and replies, and use them to improve and develop its products and models. Google says not to send confidential or regulated company code on this plan. Use a paid Gemini API key for that.

What Google says about the plan in other apps ([page of Google](https://aistudio.google.com/docs/google-ai-plan-in-other-apps), read on 28 December 2026):

- Pi is one of the apps that Google names. This is a fixed 30-day pilot through January 9, 2027. Google can change the apps, models, quotas, eligible plans and the length of the pilot.
- You need a personal Google account (`@gmail.com`) that pays for the plan itself. Shared family members, Google AI Pro and Plus, Google Workspace and Education accounts, and Google AI Ultra for Business cannot use it.
- Pi and the other named apps share one monthly allowance. It does not count against your limits in the Gemini app and other Google apps.
- When the allowance is used up, or after the pilot, connect a Gemini API key to continue in Pi. The plan keeps working in the apps of Google.
- Use the plan only in the named apps. Use in another app, an unofficial plugin or a proxy can end your access to this feature for good.

The usage display `google-ultra-usage` of the kit is on by default. After your first login, it sends the access token of the plan to the usage endpoint of Google, read-only. Google does not say whether a display like this one counts as an unofficial plugin.

1. To keep the usage display off, write `{"enabled": false}` into `<profile>/google-ultra-usage/settings.json` before the login. When Pi runs already, also run `/reload` in each open session of that profile.
2. Type `/login google-ai-ultra` in Pi, or `/login`, **Sign in with an account**, **Google AI Ultra plan**.
3. In the browser, continue with the Google account that has the plan, and allow the access.
4. Pi shows "Google AI Ultra plan connected". [Select a model](#select-a-model). Its provider name is `google-ai-ultra`.

Google ends the login after 7 days. Then log in again. When the monthly allowance is used up, Pi stops and shows the message of Google. The usage display shows the rest of the allowance in the footer and with `/usage`; it starts at the next start of Pi or after `/reload`. See [Google AI Ultra usage](../../packages/tenantext/docs/google-ultra-usage.md).

A fork of Pi, or another app built on its packages, needs its own Google client: the client in Pi is approved for Pi only.

## Codex

Pi has two providers for a ChatGPT plan:

| Provider name in Pi | Method in `/login` | What it gives |
| --- | --- | --- |
| `openai-codex` | Sign in with an account | The Codex models through ChatGPT, with the Codex limits of the plan. Not verified: which of them a plan gives. The Tenantext components of the kit use this name. |
| `openai` | Sign in with ChatGPT | The OpenAI API models on the plan. The same provider also accepts an API key. Not verified: which models a plan gives. |

Take `openai-codex` when the profile uses a Tenantext component that names it.

1. Start the profile with the start line of [the first start](../../INSTALL.md#first-start).
2. Type this in Pi:

   ```text
   /login openai-codex
   ```

3. Choose **Sign in with an account**. Pi opens a browser sign-in. On a remote machine, paste the final redirect address or the authorization code into Pi when Pi asks for it.
4. [Select a model](#select-a-model). Its provider name is `openai-codex`.

**The gateway is separate.** A Codex login belongs to Pi and to one profile. The optional Tenantext gateway uses its own key in `TENANTEXT_LITELLM_API_KEY`. One does not replace the other.

**More than one account.** [`tenant-pi account`](../../packages/tenantext/docs/accounts.md) runs in a terminal outside Pi. Use it to sign in to separate slots and to select the default for new Pi sessions. Inside Pi, the `codex-accounts` component of the kit gives a second login under the provider name `openai-codex-2`, also without the gateway. See `packages/tenantext/docs/codex-routing.md` for the routes.

## A server of your own

Use these steps for llama-swap, vLLM or another server with an OpenAI-compatible API, on this computer or in your network. [The fields of `models.json`](models-json.md) has each field and the facts of llama-swap and vLLM.

Warning: plain HTTP sends the prompt, the reply and the key without encryption. Use it on the loopback address or on a network that you trust.

1. Find the address of the server. Prove it with this request, which must return the model list. Replace the address with yours:

   ```sh
   curl -fsS http://127.0.0.1:8080/v1/models
   ```

   When the server needs a key, export it as a variable in the shell that starts Pi, and take the header from the variable. Do not type the key into the command:

   ```sh
   curl -fsS -H "Authorization: Bearer $LLAMA_SWAP_API_KEY" http://127.0.0.1:8080/v1/models
   ```

2. Choose a model. Each `id` in the reply is one model name. Use the exact text.
3. Read the file that exists, so that you keep its other providers. For another profile, replace `main` in this path and in the path of step 4:

   ```sh
   cat "$HOME/.pi/profiles/main/models.json"
   ```

4. Open the file and add your provider to its `providers` object. The subshell keeps the `umask` of your shell unchanged:

   ```sh
   (umask 077 && "${EDITOR:-vi}" "$HOME/.pi/profiles/main/models.json")
   ```

   An example for a server with a key:

   ```json
   {
     "providers": {
       "llama-swap": {
         "baseUrl": "http://127.0.0.1:8080/v1",
         "api": "openai-completions",
         "apiKey": "$LLAMA_SWAP_API_KEY",
         "models": [
           { "id": "local-chat" }
         ]
       }
     }
   }
   ```

   - `baseUrl` is the address before `/chat/completions`. It usually ends in `/v1`.
   - `apiKey` names the variable with a `$` in front. For a server without a key, write a placeholder such as `"none"`: Pi lists a custom model only when the provider has a key value.
   - `id` is the model name of step 2.

5. [Select the model](#select-a-model). Pi reads the file again when you open `/model`. A restart is not necessary.

## Select a model

Pi shows a model only when its provider has a credential. To see the models of a provider, name it, for example `github-copilot`, and use the launcher of your profile:

```sh
"$HOME/.local/bin/main" --list-models github-copilot
```

Then select one of them in one of these ways:

- **As the default**: open `/model` in Pi, select the model, and press `Ctrl+S`. Pi writes the default into `<profile>/settings.json`. You can also set `defaultProvider` and `defaultModel` there yourself.
- **For one command**: add `--model '<provider>/<model>'` to the start line, for example `--model 'llama-swap/local-chat'`.

Use thinking `off` for a model without a thinking mode. Do not register a model of Copilot, Google AI Ultra or Codex in `models.json`: Pi has its metadata.

## Verify

The first step sends no model request. The second step sends one small prompt to the provider. A reply of Copilot counts against the premium requests of the plan.

1. Check that the model is visible. Use the launcher of your profile, and the provider name or the model name as the search word. When a key variable is in use, run it in the shell that has the variable:

   ```sh
   "$HOME/.local/bin/main" --list-models local-chat
   ```

   Passed: one line with your provider and your model, for example `llama-swap  local-chat`. The columns `context` and `max-out` show the limits that Pi uses.

2. Check that the model replies. Name your profile, provider and model:

   ```sh
   "$HOME/.local/bin/main" --no-approve --model 'llama-swap/local-chat' -p 'What is 17 plus 26? Reply with the number only.'; echo "exit status: $?"
   ```

   Passed: exit status 0, and the reply holds `43`.

3. Run the command of step 1 again without the search word. Each provider that had a credential before is still in the list.

## Problems

| What you see | Why | What to do |
| --- | --- | --- |
| `No models matching` | The key variable is not set in this shell, the `apiKey` field is missing, or the model name is different. | Check the variable with `test -n "${LLAMA_SWAP_API_KEY:-}" && echo set`. Compare the `id` with `GET /v1/models`. |
| `Warning: errors loading models.json` | The file is not valid JSON, or a field has the wrong type. | Read the field path in the text. Correct the file. |
| An HTTP 404 error on the prompt | `baseUrl` has the wrong prefix. | Run the `curl` line of [a server of your own](#a-server-of-your-own), and see [the base path](models-json.md#the-base-path). |
| An HTTP 401 or 403 error on the prompt | The key is wrong, or the server needs a key and the file has a placeholder. | Set the reference and export the variable. |
| A model-not-found error from the server | The `id` is not the served name. | Use the exact `id` of `GET /v1/models`. |
| The Copilot, Google AI Ultra or Codex model is not in the list | No login in this profile, or the plan does not include the model. | Run `/login` in this profile. A login of another profile does not count. |
| `Copilot ✗ error` in the footer | The profile has a Copilot provider, but GitHub refused each token of the meter. | Run `/copilot-usage` for the source and `/tenantext-doctor` for the setup. |

Not verified: the exact error text of each server. Not tested: a login or a model reply of any provider on this page.
