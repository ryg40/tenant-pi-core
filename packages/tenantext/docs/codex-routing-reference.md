# Codex gateway: reference

[Codex routing](codex-routing.md) shows how to set up the provider `litellm-codex` of this page.

## Error messages

Each message starts with `Codex gateway`. After an HTTP failure, it has the status. It never holds the text of the gateway, a credential or the name of an account.

| Message | HTTP status | What to do |
| --- | --- | --- |
| `rejected the request` | 400, 422, other 4xx | For 400 and 422, check the model parameters |
| `denied access` | 401, 403 | Check the gateway key and the logins of the gateway |
| `route not found` | 404 | Check the address and the model |
| `request timed out before streaming` | 408, 504 | Wait for the retry of Pi |
| `rejected an account-scoped continuation` | 409 | Send the full history, or use a route with a fixed account |
| `reports a rate or account limit` | 429 | Wait for the limit to reset. The message does not say which limit it is |
| `or upstream service is unavailable before streaming` | 500, 502, 503 | Wait for the retry of Pi |
| `request failed (HTTP ...)` | Other 5xx | Look at the gateway |
| `response failed (interrupted stream)` | None | The answer is not complete. Send the prompt again |
| `request failed. Check configuration, account limits, and gateway availability.` | None, or not known | Check these three |

Pi tries again by itself after 408, 429, 500, 502, 503, 504, 520 and 524, as its retry settings allow. The kit adds no retry of its own. After a part of an answer arrived, nothing is sent again. A redirect fails, so the key never goes to another address.

## Models

- **Context.** Each model has at most 272,000 context tokens, the input limit of the gateway routes, also when the list of Pi names more. The API of Terra names 1,050,000. Not verified: that limit through Codex.
- **Terra** is GPT-6.1, not the older `gpt-6-terra`, which does not exist any more. It takes text and images. Without an entry in the list of Pi, it has 128,000 output tokens and the levels `none`, `low`, `medium`, `high`, `xhigh` and `max`. Pi then sends `off` as `none` and `minimal` as `low`.
- **Astra 6.3 and Sol 6.2.** Pi 1.12.0 lists Astra 6.3 without the level `off` and sends `minimal` as `low`, because the model refuses `none` and `minimal`. Without an entry in the list, Sol 6.2 and Astra 6.3 have no `off` either.
- **Models that Pi does not list** take the limits of GPT-6 Astra. When Pi does not have that one, the gateway turns off.
- The provider uses the API `openai-completions`, not Responses or the WebSockets of Codex. Grammar tools go as function tools, because support in the gateway is not verified.

## Prices

Pi uses the prices of its own list, else these. They are in USD per million tokens. The costs in the footer, for subagents and in the session estimate what the API would charge. They are not a bill of the gateway or of your subscription.

| Model | Input | Output | Cache read | Cache write |
| --- | ---: | ---: | ---: | ---: |
| Luna | $0.10 | $0.50 | $0.01 | $0.125 |
| Sol 6.2 | $2 | $10 | $0.10 | $2.50 |
| Astra 6.3 | $8 | $40 | $0.40 | $10 |
| Terra | $1 | $5 | $0.05 | $1.25 |

Above 272,000 input tokens, Sol, Astra and Terra cost twice as much for input and cache, and 1.5 times as much for output. A session keeps the costs that it recorded. After an update of the kit, run `/reload` to use new prices.

[Maintain the Codex extension](codex-maintenance.md) has the sources of these prices.
