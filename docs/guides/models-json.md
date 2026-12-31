# The fields of `models.json`

Pi reads providers of your own from one file, `models.json` in the folder of the profile. This page has its fields, and what is special for llama-swap and vLLM. For the steps, read [a server of your own](providers.md#a-server-of-your-own).

`install.sh` writes the file with no provider when it is absent. The facts here were read from the documentation and the source of Pi 1.0.4 and checked with `pi --list-models` there. They were not read again on the pin, `runtime.piVersion` in `config/manifest.json`.

## The registration file

The file has one `providers` object. Each key is a provider name that you choose, and one name can occur one time. A name of your own does not replace a provider that Pi includes. Do not use the name of a provider that Pi includes, such as `openai`, unless you want to change that provider.

These are the fields of one provider:

| Field | Needed | Meaning |
| --- | --- | --- |
| `baseUrl` | Yes, when the provider defines models | The API base address. See [the base path](#the-base-path). |
| `api` | Yes | `openai-completions` for llama-swap and vLLM. |
| `apiKey` | Yes, in practice | A reference to the key, or a placeholder. See [authentication](#authentication). |
| `models` | Yes | A list. Each entry needs `id`, the model name that the server uses in `GET /v1/models`. |

Pi stops the load of the file with an error text when `api` or `baseUrl` is missing, and when a field has the wrong type.

## The base path

Pi adds `/chat/completions` to `baseUrl`. So `baseUrl` is the address up to and including the prefix under which the server serves `chat/completions`.

- The documentation of llama-swap and of vLLM puts the OpenAI API under `/v1`. Then `baseUrl` ends in `/v1`. Not verified in this kit: step 1 of [a server of your own](providers.md#a-server-of-your-own) is the proof for your server.
- Do not add `/v1` when a reverse proxy in front of the server already removes or changes the prefix. Use the prefix that the proxy serves.
- Do not put `/chat/completions` into `baseUrl`.

Pi accepts `http` or `https`, a loopback address, a LAN address, and each port. The gateway has another rule: the `codex-accounts` extension of `packages/tenantext` accepts a gateway address with HTTPS, or with plain HTTP on a loopback address only, and with no user information, query or fragment.

## Authentication

- No key: Pi lists a custom model only when the provider has a key value. Give a placeholder such as `"apiKey": "none"`. The server ignores it.
- With a key: write a reference, `"apiKey": "$LLAMA_SWAP_API_KEY"`. Pi reads the variable from the environment of the process that starts Pi. The file then holds a name and no secret. Export the variable in the shell that starts Pi. See [the first start](../../INSTALL.md#first-start) for shells that do not inherit your variables.

Observed with Pi 1.0.4: a model whose key variable is not set is not in the output of `pi --list-models`. A provider with no `apiKey` field is not listed.

The variable name is your choice. Do not write the key value into `models.json`, a note or a command line.

## Model metadata

Pi needs only `id` for a model. These fields are optional:

| Field | Meaning | Pi default |
| --- | --- | --- |
| `name` | The label in the model list. | The `id` |
| `contextWindow` | The context size in tokens. | `128000` |
| `maxTokens` | The largest reply in tokens. | `16384` |
| `reasoning` | The model has a thinking mode. | `false` |
| `input` | `["text"]` or `["text", "image"]`. | `["text"]` |
| `cost` | Prices for the cost display. | All zero |

The defaults are fixed numbers of Pi. They are not facts about your model.

- Take each value from the server or from its configuration. Do not guess it.
- Set `contextWindow` when the server reports it or when you set it in the server configuration. Pi uses it to decide when to compact a session. With a wrong large value, the server can refuse a long request.
- Leave `reasoning` and `input` out when you do not know them. The defaults are the safe choice: no thinking mode, text only.

Pi 1.0.4 accepts more fields, for example `compat`, `headers`, `thinkingLevelMap` and `samplingParams`. Use one only when the Pi documentation and a test with your server show that it is needed.

## llama-swap

llama-swap is a local proxy that starts and stops model servers. The `id` is a model name of the llama-swap configuration, or one of its aliases.

From the llama-swap documentation, not verified in this kit: llama-swap loads a model at the first request for it, so the first reply can take the load time of the model. Not verified: whether `GET /v1/models` of your llama-swap version reports a context size. When it does not, read the context size from the server command of that model in the llama-swap configuration.

llama-swap is not the llama.cpp router. Do not use `/login llama.cpp` or `/llama` for it: they use the management interface of the llama.cpp router. Not verified: that interface on a llama-swap server.

## vLLM

vLLM is an inference server. The `id` is the served model name, which is not always the download name. Do not use the repository name or the path unless `GET /v1/models` shows that text. A slash in the name is valid.

From the vLLM documentation, not verified in this kit: vLLM serves a model under the name that its start command gives with the served-model-name option. Without that option, the name is the model argument of the start command: a repository name such as `example-org/example-model`, or a filesystem path.

An example with metadata from the server:

```json
{
  "providers": {
    "vllm": {
      "baseUrl": "http://192.0.2.10:8000/v1",
      "api": "openai-completions",
      "apiKey": "none",
      "models": [
        { "id": "served-model", "contextWindow": 32768, "maxTokens": 4096 }
      ]
    }
  }
}
```

The two numbers are examples, not values for your model. Not verified in this kit: the vLLM documentation says that `GET /v1/models` reports the context size of a model as `max_model_len`. Use that number for `contextWindow` when your server reports it. Set `maxTokens` to a number below it.
