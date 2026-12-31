# AgentCore Memory for Pi

This extension connects Pi to the shared Amazon Bedrock AgentCore Memory of several people. It looks for records before each prompt that you type, and its tool `agentcore_propose` proposes a fact to a project after you confirm. It is the optional kit module `agentcore`. OpenViking stays the primary memory, and no local memory changes.

Warning: recall sends each prompt that you type to AWS. A proposal that you confirm sends its text to AWS.

## Install it

Do [start and setup](../../docs/guides/memory-agentcore.md#start-and-setup). It has the install command, the config file and the key from the owner, and the start command. You need Node `>=24.0.0 <25`.

Pi loads `index.ts` from the clone, and `index.ts` loads the core beside it. So keep the clone in its place.

To switch the extension off for one start, put `AGENTCORE_MEMORY_DISABLE=1` before the start command. It then registers no hook and no tool. The same happens without a config, or with an invalid one. In each case, one fixed line says so, without a value of the config.

The guide also has [the variables](../../docs/guides/memory-agentcore.md#start-and-setup), and says [what recall and propose do](../../docs/guides/memory-agentcore.md#recall-and-propose). [The security of the shared memory](../../docs/shared-memory-security.md) says who can read what.

## For the maintainer

The extension holds no AWS logic. The core in `../agentcore-memory-core` has the config, the namespaces, the AWS client, the time limits and the data of each record. These details are not in the guide:

- The recall message has the type `agentcore-memory-recall`. The core logs each namespace that fails with a line of its own.
- The origin of a proposal is `agent: "pi"`, `harness: "pi"` and the session id of Pi. The tool returns the record id and the namespace, or the fixed code of the refusal.
- `session_shutdown` stops a recall that runs, and waits at most one second for the core to close.

The tests need no AWS package and no login. They use a fake core, and one test loads `index.ts` with the real core in a process of its own:

```sh
node --test packages/agentcore-pi/tests/
```

[The live proof](../../docs/shared-memory-live-proof.md) showed recall and propose of this extension on the real store. It started Pi with its own values. In round 0, a confirmed proposal outside the policy ended with `aws_denied`, and nothing was written. Not verified: an install on a new computer, and a Pi session of a kit profile with this package.
