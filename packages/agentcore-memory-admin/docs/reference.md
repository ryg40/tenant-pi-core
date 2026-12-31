# Reference of the memory admin script

[The steps](../README.md) are on the page of the package.

```sh
node packages/agentcore-memory-admin/bin/registry.mjs <command> --registry <file> [options]
```

## The commands

| Command | Dry run, the default | With `--apply --profile <admin>` |
| --- | --- | --- |
| `render --person <actorId>` | The user name, the policy, its size, the person config, and a note for the handoff. Exit 1 above the size limit | Not possible |
| `render --service submit\|worker` | The policy of the submit identity or the worker identity | Not possible |
| `provision --person <actorId>` | The plan and all that `render` prints. No AWS call | Creates the user, the inline policy `agentcore-memory`, the tags `purpose=agentcore-memory` and `actorId=<actorId>`, and one access key. Each part only when it differs or is missing |
| `rotate --person <actorId>` | The plan. No AWS call | Creates the second key, and prints the command that deletes the first |
| `offboard --person <actorId>` | The namespaces. With `--profile` also the records, the user, the number of its keys and the names of its inline policies | Deletes the records, the keys, the policy and the user in this order, then changes the registry file |
| `purge --project <projectId> [--person <actorId>]` | The namespaces. With `--profile` also their counts and records | Deletes these records |
| `migrate --owner <actorId> [--old-namespace <namespace>]... [--smoke-record-id <id>]` | The namespaces and the two target policies. With `--profile` also the counts, the records, and of the present policies the namespaces, the number of versions and whether they change | Deletes the test records, moves the others with only one namespace, and renews each service policy that differs |
| `check --profile <admin>` | The differences between the registry and the users, policies, keys and tags in IAM | Not possible |

A dry run with `--profile` only reads. Records are deleted and moved in batches of 100.

| Option | Effect |
| --- | --- |
| `--account <12 digits>` | The AWS account id. Without it, `render`, `migrate`, `check` and the apply step of `provision` ask AWS for it (`sts get-caller-identity`) when they have `--profile`. Without both, the output shows `<account>`, and the size counts 12 digits for it |
| `--show-values` | Prints the memory id, the account id and the names of the service users. Without it, the output has `<memoryId>`, `<account>` and `<submit user>` in their place. Do not paste such an output into the tracker |
| `--key-dir <dir>` | The folder for key files. Default: `~/.local/state/agentcore-memory-admin/keys`. Choose a folder outside every repository. The script refuses only this one |
| `--old-namespace <namespace>` | For `migrate`: one more path below `/owner/<actorId>/`, with a slash at its end. Repeat it for each path. A part of the path has letters, digits, `.`, `_` or `-`, and starts with a letter or a digit. `/owner/<actorId>/` itself and its `livecheck/` are refused |

Exit codes: 0 for done, 1 for a refusal, a failure or a difference of `check`, 2 for wrong use.

For an AWS error, the output has only the name of its class, because the text can hold data of the request. The one exception is a failed record of a delete or a move: its id, its code and its message, without control characters and with at most 200 characters.

## What an apply step refuses

It refuses before the first delete, move or new key:

| Command | Refused |
| --- | --- |
| Each | No `--profile`, the example registry, and a registry file inside this repository |
| `provision` | A policy above the size limit, before any IAM call. A user with another inline policy |
| `rotate` | A user that does not have exactly one access key |
| `offboard` | The last maintainer of a project. A user with console access, a group, an attached managed policy, an MFA device, a signing certificate, an SSH key, a service-specific credential or another inline policy: this script never creates these |
| `purge` | A listed record that names a namespace outside the rejected ones of the project, or of the one person |
| `migrate` | A service user without exactly one customer managed policy. A policy that must change and already has five versions. A smoke record with a namespace outside `/shared/` |

## The registry

The registry has the type `Registry` of [the core](../../agentcore-memory-core/README.md):

- the memory: `region`, `memoryId`
- the two service identities: `submitUser`, `workerReadUser`
- the people: `actorId`, `name`, `email`, `status` (`active` or `offboarded`), and optional `pin`
- the projects: `projectId`, `maintainers`, `members`, and optional `remotes`

`registry.example.json` is the only registry in the repository. Its people are invented: Alice, Bruno, Chen and Dana. The PIN is a number for a human reader, `XYZ` and four digits. It is no credential.

The script refuses these, and names the field, never the value:

- an id outside `[a-z0-9][a-z0-9-]{0,63}`, for example with `*`, `?` or `/`
- a person id, a project id or a PIN that is there twice
- a member or a maintainer who is no active person of the registry
- a maintainer who is no member of the project, and a project without a maintainer
- an unknown field

## The rendered policies

The namespaces come from the functions of the core, so the policies and the checks of the core have one source. Each policy names one resource, `arn:aws:bedrock-agentcore:<region>:<account>:memory/<memoryId>`.

| Statement | Action | Condition |
| --- | --- | --- |
| `Read` | `RetrieveMemoryRecords`, `ListMemoryRecords` | `StringLike` on `bedrock-agentcore:namespace` with the `read` patterns |
| `Write` | `BatchCreateMemoryRecords` | `ForAllValues:StringLike` with the `write` patterns, and `Null` `false` |
| `Move` | `BatchUpdateMemoryRecords` | `ForAllValues:StringLike` with the `move` patterns, and `Null` `false`, each on the target `bedrock-agentcore:namespace` and on the source `bedrock-agentcore:sourceNamespace` |

- **A member** has `Read` and `Write`.
- **A maintainer** also has `Move`, on the proposals, shared and rejected trees of each project that the person maintains.
- **The submit identity** has all three on `/shared/*` and `/actor/*`.
- **The worker identity** has only `Read`, on `/shared/*` and `/project/*/shared/*`.

No policy holds `GetMemoryRecord`, `DeleteMemoryRecord` or `BatchDeleteMemoryRecords`. [The policy page](../../../docs/shared-memory-policy.md) has the reasons.

The condition on the source is in the policy since 30 December 2026. A test on AWS showed that it denies a foreign source and a missing source. It does not check if the source is true: there, only the memory service refused the record. See [the source of a move](../../../docs/shared-memory-policy.md#the-source-of-a-move).

### The size of a policy

IAM counts at most 2,048 characters, without white space, for the inline policies of one user. In the example registry, Bruno, a member of one project and maintainer of another, has 1,517 characters. Chen, a member of two, has 861.

This table shows what fits with project ids of 15 characters, a memory id of 30 and an `actorId` of 6:

| Maintainer of | More projects as a member |
| --- | --- |
| 1 project | 4 |
| 2 projects | 1 |
| 3 projects | Does not fit |

Above the limit, the user keeps the old policy, and `rotate` still works. The owner decides: fewer projects for the person, or a shorter form of the policy.

## The key file

The script opens the new file before it creates the key. So when the file cannot be opened, no key is made. The file has mode 0600 and the form that AWS programs read. No file is ever overwritten:

```text
[pi-memory-person-<actorId>]
aws_access_key_id = <id>
aws_secret_access_key = <secret>
```

After another failure, for example a full disk, IAM can have a new key whose secret or config is not saved, and the output names no file. Before you run the step again, [list the keys of the user](../README.md#delete-a-key-at-once). Delete only a key that the failed run made: its `CreateDate` is the time of that run, and no key file has its id and secret. An older key stays: after the handoff, it has no file either. `provision` makes a key and a config only for a user without a key. When only the config is missing, take it from `render --show-values` and add [the line `profile`](../README.md#hand-over-the-key).

## The move of the migration

- It lists `/shared/livecheck/`, `/owner/<actorId>/livecheck/`, `/owner/<actorId>/` and each `--old-namespace`, and `/shared/` only for the smoke record. It deletes a test record when all its namespaces are inside the two `livecheck/` trees. It moves only a record with exactly one namespace. Each other record stays, and the dry run names it.
- A move keeps the record id and the text. It writes the metadata `actorId`, `harness` with `migration`, and `proposedAt` with the time of the creation. It sends no [key of the store](../../../docs/shared-memory-live-proof.md#the-store-keys), and the store keeps its own.

Each list names one exact namespace, because [the live store finds only an exact match](../../../docs/shared-memory-live-proof.md#a-list-matches-one-exact-namespace). Each delete names the namespace in which the list found the record.

## For a change of the script

```sh
node --test packages/agentcore-memory-admin/tests/
```

The tests use invented clients for IAM, STS and the memory. They need no login and no network, and they prove that a dry run without `--profile` calls no AWS. `package.json` pins the three AWS packages to exact versions.

`src/core.mjs` imports the registry functions from `../../agentcore-memory-core/src/index.mjs`. They need no installed package. The script adds two things: a refusal names the field and the rule, where the core gives only the code `config`, and it refuses a PIN that is there twice and a project without a maintainer, which the core accepts. Its own rules come first, then those of the core.

## Not verified

[The live proof](../../../docs/shared-memory-live-proof.md) ran the apply steps of `provision`, `migrate` without a record to move, `purge --person` and `offboard`. [Its list](../../../docs/shared-memory-live-proof.md#not-verified) has the steps that nobody ran: `rotate`, the move of a record, `--old-namespace`, and the purge of a whole project. Not verified either:

- The error code of a delete of a record that is gone. The script takes 404, from the service model.
- What a delete does when its `namespace` does not fit the record. The script sends the one that the list returned.
