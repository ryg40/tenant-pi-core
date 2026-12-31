# Set up AgentCore Memory

`agentcore` connects Pi to the shared AgentCore Memory of several people. OpenViking stays the primary memory, and neither local store changes. The design, the IAM rules and the security review are in [the shared memory security document](../shared-memory-security.md).

The owner first does [the owner steps](#owner-steps) and hands over two things: the person config file and the key. For a deployment with one memory for each stage, read [one memory for each stage](#one-memory-for-each-stage) too.

`<clone>` is the folder of the kit repository. The commands use the profile `main`.

## Start and setup

Warning: recall sends each typed prompt to AWS for semantic search, and the propose tool sends the text of each proposal that the person confirms. Keep sensitive material out unless the owner approves its transfer.

Give the config file as an absolute path: a relative path resolves against the directory where Pi starts, so a checkout could supply its own file.

1. Save the config file at a path outside every repository, and the key in the AWS profile that the config names.
2. When the profile does not have the module, install it once with [the modules with pi install](pi-install-modules.md). Its preparation, `npm ci --ignore-scripts` in `<clone>/packages/agentcore-memory-core`, installs `@aws-sdk/client-bedrock-agentcore` at the exact version of the `package.json` there; the extension package has none. The install line declares `<clone>/packages/agentcore-pi/index.ts`. The extension imports the shared core by a relative path, so keep the clone in place.
3. Start Pi of the same profile with the config file. For the profile `main`:

   ```sh
   env -u AGENTCORE_MEMORY_CONFIG AGENTCORE_MEMORY_CONFIG_FILE="$HOME/.config/agentcore-memory/config.json" "$HOME/.local/bin/main"
   ```

For another profile, change the launcher path. Without a launcher, put `-u AGENTCORE_MEMORY_CONFIG` and `AGENTCORE_MEMORY_CONFIG_FILE=...` into the command of [start without a launcher](../../INSTALL.md#start-without-a-launcher).

| Variable | Use |
| --- | --- |
| `AGENTCORE_MEMORY_CONFIG_FILE` | The absolute path of the person config file. |
| `AGENTCORE_MEMORY_CONFIG` | An inline value that the core reads before the file. The start line removes it, because an old shell export could replace the file. |
| `AGENTCORE_MEMORY_DISABLE` | The kill switch: with the value `1`, the extension registers nothing. It passes through the start line. |
| `AGENTCORE_PROJECT` | Overrides the project of the working directory. It passes through the start line. |

**The person config file** holds the memory id, the region, the AWS profile, the actor id and the projects of one person. It holds no key. Its fields are `MemoryConfig` in `packages/agentcore-memory-core/src/types.ts`. The registry script renders the file.

**The credentials.** No key goes into a file of the kit. The SDK uses the AWS profile that the person config names, else its default credential chain.

## Recall and propose

**Recall** runs in `before_agent_start`, for a typed user prompt only. A custom-message start and an empty prompt send nothing.

- The extension resolves the project of the Pi working directory: `AGENTCORE_PROJECT`, then the `origin` remote, then the configured directories. An `AGENTCORE_PROJECT` outside the memberships logs one static line per session, and recall runs without a project.
- The core sends one retrieval per namespace: `/shared/`, `/actor/<actorId>/` and, with a project, `/project/<projectId>/shared/`. Recall never reads a proposals namespace or a rejected namespace.
- The records form one hidden context message (`display: false`) with the heading `AgentCore Memory recall`.
- A failed or timed-out call logs one static line and does not block the turn.

**Propose** is the tool `agentcore_propose`. It takes `text` and an optional `projectId`. Without `projectId`, it resolves the project of the working directory.

- The core writes one record into `/project/<projectId>/proposals/<actorId>/` only after the person confirms. The dialog shows the target namespace as its title and the text as its message. Without a dialog, for example in `pi -p`, nothing is written.
- A refusal returns a static code, for example `project_none`, `not_member`, `text_too_long` or `not_confirmed`.
- Only a maintainer of the project moves the proposal into the shared namespace, after a review with the review CLI of the core.

The extension has no capture path: it sends no answer, tool output or turn text. `session_shutdown` closes the core.

## One memory for each stage

A deployment with one memory for each stage, for example `dev` and `prod`, writes one config file for each person and stage, each with its own memory and AWS profile.

- Do [start and setup](#start-and-setup) with the file of one stage. A second stage is a second start line with the file of that stage, or a second profile; see [add a second profile](../../POST_INSTALL.md#add-a-second-profile).
- Store the key under the profile name of the config file, in the shared credentials file.
- The deployment owns the IAM users; the registry script does not provision them.

When such a config lists projects without `remotes` and `directories`, only by `projectId` and `role`, the working directory gives no project: recall skips the shared records of the project, and a proposal without `projectId` returns `project_none`. Set `AGENTCORE_PROJECT` in the shell that starts Pi, or add `remotes` or `directories` to the projects of the private config file.

## Owner steps

1. Provision the person with the registry script. See [provisioning a person](../shared-memory-interactions.md#provisioning-a-person). The result is one IAM user, one inline policy and one person config file.
2. Hand over the key and the config file. See [key handoff](../shared-memory-interactions.md#key-handoff).

The person saves the file at the `configFile` path and does [start and setup](#start-and-setup).

To remove the module, see [Remove a memory](../memory-modules.md#remove-a-memory). The shared memory in AWS does not change.

References: [AgentCore service authorization](https://docs.aws.amazon.com/service-authorization/latest/reference/list_amazonbedrockagentcore.html)
and [Memory API reference](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/Welcome.html).

[The live proof](../shared-memory-live-proof.md) showed recall and propose in Pi, and the IAM denials that it lists. Not verified: a Pi session of a kit profile, and an installation on a new computer.
