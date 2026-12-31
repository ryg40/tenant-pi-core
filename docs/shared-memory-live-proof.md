# The live proof of the shared memory

This page is for the maintainer of the shared AgentCore memory: what the real store showed, what it does differently from its documents, and what nobody tried. The live proof ran on 15 October 2026 in rounds 0 to 4. It used a test member and a test maintainer of one project, and the person users of the registry script. One more test ran on 30 December 2026: [the source of a move](#the-test-of-the-source-of-a-move).

## Verified by the live proof

| Fact | Source |
| --- | --- |
| Recall in a Pi turn: the extension adds the hidden recall block, and the model quotes a record of it. | Round 0; round 2 for an approved record |
| The local refusal `project_none` of a propose without a project. The core makes no AWS call. | Round 0 |
| The read form with the single-valued `StringLike` (R2): a person reads their own private namespace, the project shared namespace, and `/shared/`. | Round 1 |
| The denial of `RetrieveMemoryRecords` for a person on another person's private namespace and on another person's proposals namespace: `AccessDeniedException`. | Round 1 |
| The same denial for the older read identity on a namespace outside its list: `aws_denied` in the core. | Round 0 |
| Provisioning with the apply step: the user, the inline policy, the tags, and one key file with mode 0600. | Round 1 |
| Propose in Pi: the confirmation dialog, then one record in the proposals namespace of the person with the seven propose keys. | Round 1 |
| The denial of a direct write of a person into a project shared namespace: `AccessDeniedException` on `BatchCreateMemoryRecords`. | Round 3 |
| Show, approve, and reject with the proposer, on the exact proposals namespace of the proposer. | Rounds 2 and 3 |
| The move of a maintainer under the namespace condition key (R3a), with `sourceNamespaces`. The policy of the proof had no condition on the source. After the move, the record has one namespace: the target. | Rounds 2 and 3 |
| An update without `content` keeps the text and the record id. | Round 2 |
| The record after a move holds the seven propose keys and the two review keys. The reason stays in the ledger and does not reach the record. | Rounds 2 and 3 |
| The proposer cannot read the rejected namespace (`AccessDeniedException`), and recall does not return the rejected text. | Round 3 |
| The migration apply: the test records and the smoke record deleted, a new default version of the two service policies, the old versions deleted. The worker identity then reads a project shared namespace and is denied on the old owner tree. | Round 3 |
| The purge of the rejected namespace of one person with `--person`. | Round 4 |
| Offboarding with the apply step: the records, the access key, the inline policy, the user, and the registry change. | Round 4 |
| The error of a deleted key: `UnrecognizedClientException` on `RetrieveMemoryRecords`, and `recall failed (aws_failed)` in the core. | Round 4 |
| The rule for the source of a move (R3a), for a maintainer and for the submit identity: no foreign record moved. [The test](#the-test-of-the-source-of-a-move) says what the rule stopped and what the service stopped. | 30 December 2026 |
| [The lag of the list index](#the-lag-of-the-list-index) | Rounds 2 to 4 |
| [The store keys](#the-store-keys) | Rounds 0 to 3 |

## Not verified

**Rights**

- That AWS denies a move by a member who is no maintainer into a shared namespace, and a move by a maintainer into another project. The test of the source used only allowed targets.
- That the memory service always refuses a false source.
- An approval by a live user under the new rule. The test used roles, not IAM users. The policy simulator of AWS allowed a move from an own source for the live maintainer, and denied one from a foreign source or without a source.
- Which values the condition keys hold for `BatchUpdateMemoryRecords`. The test shows only which requests AWS denied.
- The denial of a batch in which one target is allowed and another is not.
- How the store evaluates a namespace condition on the delete actions, and what `DeleteMemoryRecord` does when the `namespace` of the request does not match the record.
- Whether a CloudTrail record holds the text of a search query.

**Steps that nobody ran on the real store**

- The key rotation; the global submit with the narrowed policy; a time-out of recall; the kill switch in a session.
- One Bitwarden Send with the key file and the config file. The Bitwarden help does not say that one file Send holds two files.
- The purge of a whole project that has rejected records. The proof purged the rejected namespace of one person. The offline tests use a fake store with the exact match of the real one.
- The migration move and `--old-namespace`. The migration of round 3 had no record to move.

**Behaviour of the store**

- Whether the metadata map of an update replaces or merges the stored map. The store keys stay after a move that does not send them. That does not answer the question for the other keys, because a move sends the whole map of the proposal.
- The error code of a delete of a record that is gone. The admin tool counts 404 as done, from the HTTP status of `ResourceNotFoundException` in the service model. It prints each other code and stops. The failed delete of round 4 ran the code before this output and named no code.

## The test of the source of a move

<a id="what-a-proof-of-the-source-needs"></a>The test ran on 30 December 2026 on the real AWS service, with a new memory, invented records, and two roles that had the rendered policies of a maintainer and of the submit identity. Each target was allowed. A foreign record lies outside the namespaces of the identity. The test program ended with exit 1: in 3 of the 23 requests, those with a false source, it expected a refusal by the policy, but the memory service refused them.

| Request | Result |
| --- | --- |
| Move a foreign record, with its right source | Denied |
| Move a foreign record, with an allowed source that is false | The policy let the request pass. The memory service refused the record: `404`, "The memory record was not found" |
| Move a foreign record, without a source | Denied |
| A batch: a record with an allowed source, and a record with a foreign source, in both orders | Denied |
| A batch: a record with an allowed source, and a foreign record without a source, in both orders | Denied |
| The maintainer: an approval and a rejection. The submit identity: an update in place. | Allowed |

AWS denied a mixed batch as a whole. The test read each record of a denied request again after 60 seconds, unchanged. Those that the service refused were also unchanged.

So the policy checks the source that the request names. That this source is the true one is a check of the service, not of the policy.

In the deployment of the proof, the maintainer policy has the rule since 30 December 2026. The submit identity does not have it yet.

## The behaviour of the live store

### The lag of the list index

The list index lags behind a write. The texts of the kit say one to five minutes. The longest lag that the proof measured was about two minutes (round 4). Not verified: the upper bound of five minutes.

- Right after a proposal, show, approve, and reject give `proposal_missing`, because they find the proposal through a list.
- Right after a move, the list of the proposals still shows the record, and the list of the target does not show it yet.
- Right after a delete, a list still shows the record. One minute after the purge of round 4, an offboarding still listed the purged record, and its delete failed. [The admin page](../packages/agentcore-memory-admin/README.md#the-lag-of-the-list-index) says how the tool counts such a delete now.

Wait a few minutes and run the step again.

### A list matches one exact namespace

A `ListMemoryRecords` call with the proposals tree of a project as `namespace` returned no record. The same call with the proposals namespace of the one proposer returned the proposal. The core and the AWS CLI gave the same answers. A purge dry run with the rejected tree listed nothing, and with the rejected namespace of one person it listed the record. So approve and reject need the proposer, and the admin tool lists exact namespaces only.

### The store keys

The store adds its own keys to the metadata of each record. A list and a retrieve return two of them as text: `x-amz-agentcore-memory-recordType` with the value `BASE`, and `x-amz-agentcore-memory-strategyType` with the value `NONE`. They are fixed words, no data of the record.

The core keeps each metadata value of text type. So the two keys reach the recall block (round 0), the lines of `proposals list` (round 1), and the first ledger line of a move (rounds 2 and 3). From the code: the preview of approve and reject shows them too. The last ledger line holds only the metadata of the move.

A move never sends a store key. After a move, a `GetMemoryRecord` read with the admin login showed four store keys: the two above, `x-amz-agentcore-memory-createdAt`, and `x-amz-agentcore-memory-updatedAt` (round 2). Not verified: the value type of the two time keys. The core does not show them.

## Where the facts come from

- **Live check:** checks of the owner on the real store, before the proof. A memory with no strategy accepts `BatchCreateMemoryRecords`. `ForAllValues:StringLike` on `bedrock-agentcore:namespace` denied a write outside the list and allowed a write inside it. A retrieval with a read policy of the same form returned the record. A list of ten records by exact namespace matched the send.
- **Live proof:** the rounds of this page. The records of both are in the private tracker of the owner.
- **Service model:** the `bedrock-agentcore` API model of the AWS SDK for Python, API version 2024-02-28. It gives the shapes and limits that the API reference also states: the id patterns, a text of 16,000 characters, 20 metadata keys, `topK` from 1 to 100, and the filter operators.
