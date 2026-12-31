# The policy of the shared memory: rules, examples, threats, and sources

This page is for a reviewer who checks the rights of the shared AgentCore memory, and for a developer who changes a rule. For the short answer, read [the security of the shared memory](shared-memory-security.md).

[The registry script](../packages/agentcore-memory-admin/README.md) renders each policy from the private registry, so the rules hold for every person. `S1` to `S29` are [the sources](#sources).

## Namespaces and ids

A namespace is a path with a leading and a trailing slash (`S3`). The trailing slash stops a wrong match: `/project/example-site/` does not match `/project/example-site-2/`. [The table of the namespaces](shared-memory-security.md#who-can-read-and-write) says what each one holds.

An id, `projectId` or `actorId`, matches `[a-z0-9][a-z0-9-]{0,63}`. It holds none of the characters `*`, `?`, `/`, `{`, `}`, and `:`. `StringLike` in IAM reads `*` and `?` as wildcards (`S12`), so an id with one would widen a policy.

## The policy rules

| Rule | Statement | Source |
| --- | --- | --- |
| R1 | Each statement names one resource, the ARN of the one memory, and never `*`. | `S1`, `S25` |
| R2 | The read actions are `RetrieveMemoryRecords` and `ListMemoryRecords`. Both carry the condition key `bedrock-agentcore:namespace` in `StringLike`, with one pattern for each allowed tree, for example `/actor/chen/*`. | `S2`, `S4`, `S12` |
| R3 | The write action of a person is `BatchCreateMemoryRecords`. The statement uses `ForAllValues:StringLike` on `bedrock-agentcore:namespace`: each value that AWS puts into the key must match. A batch can hold several records, but the documents of AWS do not say that the key then holds several values; see [one value or several](#one-value-or-several). | `S2`, `S7`, `S11`, live check |
| R3a | The move action of a maintainer is `BatchUpdateMemoryRecords`, with `ForAllValues:StringLike` on `bedrock-agentcore:namespace` and the proposals, shared, and rejected trees of the project. The submit identity holds the same action for `/shared/*` and `/actor/*`. The request names `sourceNamespaces`, the old place, and `namespaces`, the new place. The statement has the same patterns on `bedrock-agentcore:sourceNamespace`, and `Null` requires a source (R4). Tested on AWS on 30 December 2026: the rule checks the source that the request names, not if it is true; see [the source of a move](#the-source-of-a-move). | `S2`, `S9`, `S11`, `S27` |
| R4 | Each `ForAllValues` condition has a `Null` condition with the value `false` beside it, because `ForAllValues` is true when the key is absent or empty. `Null` requires the key, not a value for each record of a batch. In the `Move` statement, this holds for the target and for the source. | `S11`, `S12` |
| R5 | No rendered policy holds `GetMemoryRecord`, which reads a record by its id. The review uses `ListMemoryRecords` on the one exact proposals namespace. | `S2`, `S8` |
| R6 | No person, no maintainer, and no service identity holds `DeleteMemoryRecord` or `BatchDeleteMemoryRecords`. Only the owner's admin login deletes. | `S2`, `S8` |
| R7 | No person holds `CreateEvent` or an action of the control plane. A member who is no maintainer holds no `BatchUpdateMemoryRecords`; a maintainer holds it for the move. | `S2` |
| R8 | A person has one inline policy. IAM counts at most 2,048 characters for the inline policies of one user, without white space. `render` prints the count, and `provision` refuses a policy above the limit. `rotate` writes no policy, so the limit does not stop it. The check of the source makes the policy of a maintainer longer; see [the size](../packages/agentcore-memory-admin/README.md#the-size-of-a-policy). | `S13`, `S14` |
| R9 | The core sends the request field `namespace`, never `namespacePath`. Each recall query, show, approval, and rejection names one exact namespace, because the store reads `namespace` as an exact match. Only `proposals list` without `--actor` sends a tree, and it gets no record. | `S5`, `S6`, live proof |
| R10 | No policy uses the condition key `bedrock-agentcore:namespacePath`. | `S2`, `S4` |

A new fact about AWS needs a source in [the table](#sources). When code changes a fact of a rule, change this page in the same change.

### What AWS changed since the design

The service data of AWS (`S2`) changed after the design of October 2026. Read on 30 December 2026, version `v1.5`:

- **`BatchUpdateMemoryRecords` has a second key, `bedrock-agentcore:sourceNamespace`**, for the source of the move. The design expected that `bedrock-agentcore:namespace` also covers the source. The rendered `Move` statement now uses the new key; see [the source of a move](#the-source-of-a-move).
- **The delete actions and `GetMemoryRecord` list `bedrock-agentcore:namespace`.** At the design they listed no condition key, and that was the reason of R5 and R6. AWS sets the key only when the request names a namespace (`S4`). The rules stay as they are. [How the store evaluates the key](shared-memory-live-proof.md#not-verified) is not verified.
- **The read actions list `bedrock-agentcore:namespacePath`.** The API reference now describes `namespace` as an exact match, as the real store always did, and `namespacePath` for a tree. The kit does not use it.

### The source of a move

A move names the old place of the record in `sourceNamespaces` and the new place in `namespaces`. The script renders a `Move` statement with a condition on both. By the documents of IAM, it allows a request only when each value that AWS puts into the two keys lies in the allowed namespaces, and it gives no permission to a request without any source. An update that leaves the record where it is names the same namespace twice, and the statement allows it.

- **A user that exists gets this rule only when the owner [applies it](../packages/agentcore-memory-admin/README.md#the-rendered-policies).** Without it, treat a maintainer's key or the submit identity, together with a known record id, as a possible way to move that record into its own namespaces.
- **What the test on AWS proved.** AWS denied each move of a foreign record with its right source or with no source, for a maintainer and for the submit identity.
- **The source is a statement of the caller.** The policy let a request pass that named an allowed source for a foreign record. The memory service then refused the record with `404`, and it stayed unchanged. That is behavior of the service, not of the policy, and no document of AWS that we know promises it.
- **A batch can hold records with and without a source.** `Null` only checks that the key has a value. In the test, AWS denied each batch with a foreign or missing source.

[The live proof](shared-memory-live-proof.md#the-test-of-the-source-of-a-move) has the test. The offline tests of the kit use a small model of the IAM operators, not IAM.

### One value or several

The documents of AWS do not fit together here. A batch can hold several records, each with its own namespaces (`S7`, `S9`). But the service data lists `bedrock-agentcore:namespace` and `bedrock-agentcore:sourceNamespace` with the type `String` (`S2`). That means one value; a key with several values has the type `ArrayOfString`. For a key with one value, IAM advises against `ForAllValues` and `ForAnyValue`, because they can make a policy too wide (`S11`). So the documents do not settle which values AWS puts into the keys for a batch. The test showed only the result: AWS denied each batch with a foreign or a missing source.

The kit keeps `ForAllValues:StringLike` with `Null` `false`, for these reasons:

- It fits both cases. With one value, that value must match. With several, each one must match.
- `ForAllValues` alone is true when the key is absent. `Null` closes that gap (`S11`, `S12`).
- The real store followed this form for the target of a create and for the source of a move: it denied what is outside the list and allowed what is inside.
- No source shows that a plain `StringLike` is safer. For a key with several values, IAM requires a set operator (`S11`).

Not tested: a batch with an allowed and a foreign target.

### The fallback

The test found no move of a foreign record, so the kit does not use the fallback. When a later check shows that a maintainer can move a record into another project or out of one, for example because the service no longer refuses a false source, the fallback of the design is the delete form: an approval copies the proposal into the shared namespace and then deletes it, and a rejection only deletes it. Only a maintainer then holds `DeleteMemoryRecord`. This changes the contract of the core and needs the coordinator's word.

## Example: a member of two projects

Chen is a member of two projects and a maintainer of none. `<account>` and `<memoryId>` stand for values of the private registry.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "Read",
      "Effect": "Allow",
      "Action": ["bedrock-agentcore:RetrieveMemoryRecords", "bedrock-agentcore:ListMemoryRecords"],
      "Resource": "arn:aws:bedrock-agentcore:us-east-1:<account>:memory/<memoryId>",
      "Condition": {
        "StringLike": {
          "bedrock-agentcore:namespace": [
            "/shared/*",
            "/actor/chen/*",
            "/project/example-project/shared/*",
            "/project/example-project/proposals/chen/*",
            "/project/example-site/shared/*",
            "/project/example-site/proposals/chen/*"
          ]
        }
      }
    },
    {
      "Sid": "Write",
      "Effect": "Allow",
      "Action": ["bedrock-agentcore:BatchCreateMemoryRecords"],
      "Resource": "arn:aws:bedrock-agentcore:us-east-1:<account>:memory/<memoryId>",
      "Condition": {
        "ForAllValues:StringLike": {
          "bedrock-agentcore:namespace": [
            "/project/example-project/proposals/chen/*",
            "/project/example-site/proposals/chen/*"
          ]
        },
        "Null": {"bedrock-agentcore:namespace": "false"}
      }
    }
  ]
}
```

## Example: a maintainer

Bruno is a maintainer of `example-site`. The `Read` list of the policy also holds `/project/example-site/proposals/*` and `/project/example-site/rejected/*`. The policy has one more statement:

```json
{
  "Sid": "Move",
  "Effect": "Allow",
  "Action": ["bedrock-agentcore:BatchUpdateMemoryRecords"],
  "Resource": "arn:aws:bedrock-agentcore:us-east-1:<account>:memory/<memoryId>",
  "Condition": {
    "ForAllValues:StringLike": {
      "bedrock-agentcore:namespace": [
        "/project/example-site/proposals/*",
        "/project/example-site/shared/*",
        "/project/example-site/rejected/*"
      ],
      "bedrock-agentcore:sourceNamespace": [
        "/project/example-site/proposals/*",
        "/project/example-site/shared/*",
        "/project/example-site/rejected/*"
      ]
    },
    "Null": {
      "bedrock-agentcore:namespace": "false",
      "bedrock-agentcore:sourceNamespace": "false"
    }
  }
}
```

By the documents of IAM, the statement allows the move only when both keys have a value and each value that AWS puts into them matches one of the three trees. For the source, a test on AWS showed it; if the source is true, only the service checks; see [the source of a move](#the-source-of-a-move). The policy holds no `BatchCreateMemoryRecords` on `/project/example-site/shared/*`: a maintainer promotes by a move, not by a new record.

## Threats

| Threat | Control | What is left |
| --- | --- | --- |
| The key of a member who is no maintainer is stolen | The policy limits reads to the scope of the person, and writes to the person's proposals. | Until the owner deletes the key in IAM, the thief reads all that the person can read, and writes proposals. `rotate` alone does not stop the old key. |
| A maintainer's key is stolen | No delete right. The ledger of the maintainer holds each record that was reviewed with the tools. | The thief also reads all proposals and rejected records of the project, moves records between its trees, and can change the text of approved ones (`S27`). With the rule for the source, a test on AWS stopped each move from another project; one case only through the memory service. See [the source of a move](#the-source-of-a-move). A maintainer or the owner must find and repair wrong records. |
| A proposal tries to steer agents | Recall never reads proposals. A maintainer reads the text before the approval. The recall block marks records as reference data. | After a wrong approval, every member's agent sees the text until the owner or a maintainer takes it out. |
| An agent writes without its person | The propose tool of Pi and the review command ask before each write. The review command needs a terminal, and no flag skips the question. | The question is not in IAM. An agent that can run commands with the AWS profile of the person can call AWS itself. |
| A record carries a secret | The proposal shows the text before the write. The submit has a review. | A person confirms it anyway. The record is in AWS until a delete. |
| A prompt carries a secret, and recall sends it | The kill switch `AGENTCORE_MEMORY_DISABLE=1`. Recall skips an empty prompt. | No part of the kit looks for a secret in a prompt. AWS keeps the text under its data protection terms (`S19`). |
| A wrong project in the config | IAM denies the query. The core logs one line, and the turn goes on. | None for the store. The person sees no project records until the correction. |
| `ForAllValues` with an absent key | The `Null` condition (R4). The tests of the script check it in each policy. | `Null` does not look at each record of a batch. AWS still denied a batch in which only some records named a source; see [the source of a move](#the-source-of-a-move). |
| A read of any record by its id | No rendered policy holds `GetMemoryRecord` (R5). | None for people and workers. The admin login can read each record. |
| Rejected records hold old or wrong text | Recall never reads them. Only the maintainers and the admin login can list them. The owner purges them. | The text stays in AWS until the purge. |
| An id with a wildcard | The registry and the core refuse it. | None |
| A policy above the size limit of IAM | `provision` refuses it (R8). | A person with many projects needs a decision of the owner: fewer projects or a managed policy. |
| A batch with mixed namespaces | `ForAllValues` gives no permission when one value that AWS puts into the key is outside the list. | For the sources of a batch, a test on AWS showed the denial. Not verified: a batch with a foreign target, and which values AWS puts into the key; see [one value or several](#one-value-or-several). |
| A crash after the move and before the last ledger line | The move is one call, so the record is in one namespace, never in two. The ledger line before the call names the intent. | Once the list caught up, a second approval finds no proposal and stops. The maintainer looks into the shared list. |
| Nobody sees a misuse | CloudTrail logs a call with its identity, when the owner turned on data events for the memory (`S18`). | Without data events, there is no log of the calls on records. |
| A former member keeps local copies | None | The person keeps what their agent already read. |
| The admin login is misused | Only the coordinator uses it, after a dry run and the owner's word. | A wrong apply step after a wrong dry run, or the loss of a record newer than the dry run |

## Sources

Read again on 30 December 2026: `S1`, `S2`, `S4`, `S6`, `S11` to `S13`, `S18`, `S19`, and `S27`. For the other pages, only the address was checked. The live check, the live proof, and the service model are described in [the live proof](shared-memory-live-proof.md#where-the-facts-come-from).

| Id | Source | Used for |
| --- | --- | --- |
| `S1` | [Actions, resources, and condition keys for Amazon Bedrock AgentCore](https://docs.aws.amazon.com/service-authorization/latest/reference/list_amazonbedrockagentcore.html), Service Authorization Reference. | The action names, the resource ARN format and the condition keys (R1). |
| `S2` | [The service reference data of bedrock-agentcore](https://servicereference.us-east-1.amazonaws.com/v1/bedrock-agentcore/bedrock-agentcore.json), the machine-readable copy of `S1`. | The condition keys of each action (R2 to R7, R10), and the type `String` of the two namespace keys; see [what AWS changed](#what-aws-changed-since-the-design). |
| `S3` | [Memory organization in AgentCore Memory](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-organization.html), section "Long-term memory organization". | The namespace format with a leading and a trailing slash; the `{actorId}` variable; the prefix collision example. |
| `S4` | [Specify long-term memory organization with namespaces](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/specify-long-term-memory-organization.html), developer guide. The page of the design, "Memory scoping with namespaces", is gone. | The namespace format in a policy, and how a condition works when its key is absent (R2, R4, R10). |
| `S5` | [RetrieveMemoryRecords](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_RetrieveMemoryRecords.html) and [SearchCriteria](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_SearchCriteria.html), API reference. | The request fields `namespace`, `namespacePath`, `searchCriteria.searchQuery`, `topK`, `metadataFilters` (recall, R9). |
| `S6` | [ListMemoryRecords](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_ListMemoryRecords.html), API reference. | `namespace` as an exact match and `namespacePath` for a tree; `metadataFilters` (review list, R9). |
| `S7` | [BatchCreateMemoryRecords](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_BatchCreateMemoryRecords.html) and [MemoryRecordCreateInput](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_MemoryRecordCreateInput.html), API reference. | Up to 100 records for each call; `requestIdentifier`, `namespaces`, `content.text` of at most 16,000 characters, `timestamp`, `metadata` with at most 20 keys (propose, approve, R3). |
| `S8` | [DeleteMemoryRecord](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_DeleteMemoryRecord.html), [BatchDeleteMemoryRecords](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_BatchDeleteMemoryRecords.html) and [GetMemoryRecord](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_GetMemoryRecord.html), API reference. | The delete and the get request with `memoryRecordId` and an optional `namespace`, which the pages say is used for IAM condition key authorization (R5, R6, purge, offboarding). |
| `S9` | [BatchUpdateMemoryRecords](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_BatchUpdateMemoryRecords.html), API reference. | The batch update request with `namespaces` and `sourceNamespaces` per record (the move of approve and reject, the submit identity, R3a). |
| `S10` | [MemoryMetadataFilterExpression](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_MemoryMetadataFilterExpression.html) and [MemoryRecordSummary](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_MemoryRecordSummary.html), API reference. | The filter operators on metadata; the summary fields of a listed record, including `metadata` and `score`. |
| `S11` | [Single-valued vs. multivalued context keys](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-single-vs-multi-valued-context-keys.html), IAM User Guide. | `ForAllValues` for a key with several values; the rule that `ForAllValues` returns true when the key is absent, and the advice to add `Null` with `false`; the advice against set operators for a key with one value (R3, R3a, R4). |
| `S12` | [IAM JSON policy elements: Condition operators](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_condition_operators.html), sections "String condition operators" and "Condition operator to check existence of condition keys". | `StringLike` with the wildcards `*` and `?`; the `Null` operator (R2, R4, the id rule). |
| `S13` | [IAM and AWS STS quotas](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_iam-quotas.html), section "IAM and STS character limits". | The size limit of the inline policies of one user; white space is not counted (R8). |
| `S14` | [Managed policies and inline policies](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_managed-vs-inline.html), IAM User Guide. | One inline policy per person; the trade-off with a managed policy (R8). |
| `S15` | [Remove or deactivate an IAM user](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_users_remove.html). | The order of the offboarding deletes: keys and inline policies before the user. |
| `S16` | [Security best practices in IAM](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html) and [Managing access keys for IAM users](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_access-keys.html). | Least privilege; one key per use; rotation with two keys; a maximum of two access keys per user (provisioning, key handoff). |
| `S17` | [Shared config and credentials files](https://docs.aws.amazon.com/sdkref/latest/guide/file-format.html), AWS SDKs and Tools Reference Guide, and [Setting credentials in Node.js](https://docs.aws.amazon.com/sdk-for-javascript/v3/developer-guide/setting-credentials-node.html), SDK for JavaScript v3. | The named profile of a person; the default credential chain of the SDK (key handoff, recall). |
| `S18` | [Logging data events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-data-events-with-cloudtrail.html), CloudTrail User Guide. The AgentCore page of the design is gone. | Trails do not log data events by default; the type `AWS::BedrockAgentCore::Memory` (threats). |
| `S19` | [Data protection in Amazon Bedrock AgentCore](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/data-protection.html), developer guide. | The handling of prompt and record text by AWS (data that leaves the computer). |
| `S20` | [AgentCore pricing](https://aws.amazon.com/bedrock/agentcore/pricing/). | The cost per stored record and per retrieval call. |
| `S21` | [About Send](https://bitwarden.com/help/about-send/), [Send lifespan](https://bitwarden.com/help/send-lifespan/) and [Send privacy](https://bitwarden.com/help/send-privacy/), Bitwarden help. | The deletion date, the expiration date, the maximum access count and the password of a Send (key handoff). |
| `S24` | [Structured metadata for long-term memories](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/long-term-memory-metadata.html), developer guide. | The metadata keys and the filters on records (propose). |
| `S25` | [Identity and access management for AgentCore](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/security-iam.html), developer guide. | Identity-based policies on the memory resource (R1). |
| `S26` | "Self-managed memory records", developer guide. The page is gone, and no new source is named here. | Records written as they are, without a strategy or extraction. |
| `S27` | [MemoryRecordUpdateInput](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_MemoryRecordUpdateInput.html), API reference, field `sourceNamespaces`. | The sentence "The namespaces of the source memory record being updated. This value is used for IAM condition key authorization."; `namespaces` as the updated list with at most one item (the move, R3a). |
| `S28` | [CreateUser](https://docs.aws.amazon.com/IAM/latest/APIReference/API_CreateUser.html), [CreateLoginProfile](https://docs.aws.amazon.com/IAM/latest/APIReference/API_CreateLoginProfile.html), [PutUserPolicy](https://docs.aws.amazon.com/IAM/latest/APIReference/API_PutUserPolicy.html), [GetUserPolicy](https://docs.aws.amazon.com/IAM/latest/APIReference/API_GetUserPolicy.html), [TagUser](https://docs.aws.amazon.com/IAM/latest/APIReference/API_TagUser.html) and [CreateAccessKey](https://docs.aws.amazon.com/IAM/latest/APIReference/API_CreateAccessKey.html), IAM API reference. | A password from `CreateLoginProfile` gives console access, so a user without it has none; the inline policy and the tags of a user; a stored policy comes back URL-encoded; the secret key is shown only in the response of `CreateAccessKey` (provisioning, key handoff). |
| `S29` | [Versioning IAM policies](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_managed-versioning.html), IAM User Guide, and [CreatePolicyVersion](https://docs.aws.amazon.com/IAM/latest/APIReference/API_CreatePolicyVersion.html) and [DeletePolicyVersion](https://docs.aws.amazon.com/IAM/latest/APIReference/API_DeletePolicyVersion.html), IAM API reference. | A managed policy has at most five versions; a new version can become the default; the default version cannot be deleted (migration). |
