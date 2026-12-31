# Shared AgentCore memory: who can read and write, and what protects it

The shared memory is one Amazon Bedrock AgentCore Memory for several people and their agents. This page helps you decide if a team can use it.

- **Reading.** Each person reads the records for everyone, the approved records of their projects, their own private records, and their own open proposals. A maintainer of a project also reads all its proposals and rejected records. IAM, the access control of AWS, denies the rest.
- **Writing.** A member who is no maintainer can only propose a record. A maintainer can also move and change the records of the project. Until a maintainer approves a proposal, no recall gives it to an agent.
- **Deleting.** No person has the right to delete a record. Only the admin login of the owner deletes.
- **What this does not stop.** IAM checks the place of a record, not its text, and it does not know if a person confirmed a write. Each prompt with recall on goes to AWS. Some denials were never tried on the real store. Read [what does not protect you](#what-does-not-protect-you) before you decide.

Each person has one IAM user, one access key, and one inline policy. The memory uses no strategy and no extraction, so AWS writes no records of its own from your texts.

## Who can read and write

A namespace is the path of a record. Each record has exactly one.

| Namespace | Holds | Who can read | Who can write or move records in | Who can move out or delete |
| --- | --- | --- | --- | --- |
| `/shared/` | Records for everyone | Every person, the worker identity, the submit identity | The owner, with the reviewed submit script | The owner, with the admin login |
| `/project/{projectId}/shared/` | Approved records of one project | The members of the project, the worker identity | The maintainers of the project, by an approval | The owner, with the admin login; the maintainers can move a record out |
| `/project/{projectId}/proposals/{actorId}/` | Proposals of one person | That person, the maintainers of the project | That person, by a proposal; the maintainers can move a record back in | The maintainers, by an approval or a rejection; the owner, at offboarding |
| `/project/{projectId}/rejected/{actorId}/` | Rejected proposals of one person | The maintainers of the project; the person only as a maintainer | The maintainers, by a rejection | The owner, with the admin login; the maintainers can move a record out |
| `/actor/{actorId}/` | Private records of one person, across projects | That person, and the submit identity of the owner | The owner, with the reviewed submit script | The owner, with the admin login |

A maintainer is also a member and has both rights. The submit identity can also move a record between `/shared/` and `/actor/*`, but the script does not do so.

The admin login of the owner can also read each record. Recall, the search before each prompt, reads only the first two rows for the current project and the private records of the person. It never reads a proposal or a rejected record.

Besides the people, there are three identities. The first two are fixed IAM users that the private registry names.

| Identity | Can do | Used by |
| --- | --- | --- |
| Submit identity | Read, create, and update `/shared/*` and `/actor/*` | The owner, with the reviewed submit script only |
| Worker identity | Read `/shared/*` and `/project/*/shared/*`, the approved records of every project | Agent workers of the owner, for read-only checks |
| Admin login | Change IAM, read and delete each record | The coordinator, the agent session that works for the owner, after a dry run and the owner's word |

The owner is a person too, with a person user for their own agents. The submit identity is separate, so the key that every agent turn of the owner uses cannot write a record that everyone reads.

## What protects the shared memory

- **IAM on each call.** A key reads only what the table gives its person. The key of a member who is no maintainer writes only that person's proposals. The live proof showed that AWS denies a member's read of another person's private records and proposals, and a direct write into the approved records.
- **A review before others see it.** A maintainer reads the text and then moves it. The private ledger of the maintainer keeps the text and the reason.
- **A question before each write.** The propose tool of Pi and the review command show the text and write only after a yes.
- **No key in the kit.** The kit writes no secret key into the person config file, the repository, or a log. The logs of recall, propose, and review hold no prompt, no record text, and no error text of the AWS software. The admin script does print the AWS error text of a failed delete or move.
- **One registry.** A script renders each policy from the private registry of the owner, and refuses an id with a wildcard. It changes IAM only with `--apply` and the admin login; the default is a dry run.

## What does not protect you

- **The question is a rule of the tools, not of IAM.** An agent that can run commands with the AWS profile of its person can call AWS without the question. With the key of a maintainer, it can also approve.
- **A maintainer can do more with the key than the tools offer.** An update of a record can also carry a new text. The policy allows an update inside the project, so a maintainer, or a thief of that key, can change approved records. A maintainer can also approve their own proposal: no check asks for a second person.
- **The policy checks the source that a move names, not if it is true.** The rule allows a move only from a namespace of the own scope, and refuses a request without a source. In a test on AWS on 30 December 2026, no maintainer and no submit identity moved a foreign record. When the request named a false, allowed source, only the memory service refused the record, not the policy. A user that exists gets the rule only when the owner [applies it](../packages/agentcore-memory-admin/README.md#the-rendered-policies). So count such a move as possible for an identity without the rule. See [the source of a move](shared-memory-policy.md#the-source-of-a-move).
- **Text can mislead a model.** The recall block says that records are reference data, not instructions. A model can still follow a text. The review is the main control.
- **Prompts leave the computer.** Recall sends the full prompt as a search query. No part of the kit looks for a secret in it. `AGENTCORE_MEMORY_DISABLE=1`, set in front of the start command of the agent, stops recall and proposals for that session.
- **A stolen key works until its deletion in IAM.** See [the threats](shared-memory-policy.md#threats).
- **AWS does not log the calls on records by default.** They are data events of CloudTrail, the audit log of AWS. The owner must turn on data events for the type `AWS::BedrockAgentCore::Memory`. The kit does not do it.

Not verified on the real store: that AWS denies an approval by a member who is no maintainer, or a batch with one forbidden target. [The live proof](shared-memory-live-proof.md#not-verified) has the full list.

## Who can read a proposal

- **After you confirm it**, you, the maintainers of the project, and the admin login can read it.
- **After an approval**, each member of the project, each later member, and the worker identity can read it. Its metadata names you as the author.
- **After a rejection**, the maintainers and the admin login can read it until the owner purges it or offboards you. You can read it only as a maintainer. The reason is only in the ledger of the maintainer, so ask that person.

The metadata of a proposal are `actorId`, `projectId`, `agent`, `harness`, `host`, `session`, and `proposedAt`. `host` is a label from the person config, best a short word and not a host name. Without a label, it is the host name of the computer.

## What stays when a person leaves

[Offboarding](shared-memory-interactions.md#offboarding) deletes the private records, the open proposals, and the rejected records of the person, then the keys and the user. These stay:

- Records below the exact paths that offboarding lists, for example in `/actor/{actorId}/notes/`; see [its steps](shared-memory-interactions.md#offboarding).
- The approved records of the person in each project. The members read them as before, and the metadata still names the author.
- The ledgers of the maintainers, with the texts of the proposals that they reviewed.
- The entry of the person in the private registry, with the status `offboarded`, and the copy of the key in the Bitwarden of the owner. The deleted key opens nothing.
- What the agents of the person already read, on the person's computer. The person can keep it.

## Data that leaves the computer

| Step | Data | Goes to | When |
| --- | --- | --- | --- |
| Recall in Pi | The full prompt text as a search query, one request for each namespace, over TLS; the signature of the person's key | AWS, the memory | Each typed prompt |
| Propose | The text and the metadata | AWS, then the maintainers of the project | After the person confirms |
| Approve | The record id, both namespaces, the metadata, `approvedBy`, and `approvedAt`; no text | AWS | After the maintainer confirms |
| Reject | The record id, both namespaces, the metadata, `rejectedBy`, and `rejectedAt`; no text and no reason | AWS | After the maintainer confirms |
| Review list | The record ids and namespaces; the proposals come back | AWS | Each list, show, approval, and rejection |
| Purge, offboarding | The record ids to delete and their namespaces | AWS, a delete | After the dry run and the owner's word |
| Submit | The reviewed record texts | AWS | After the owner's review, with `--send` |
| Provisioning | The `actorId` in the IAM user name and in a tag; the policy | AWS IAM | At the apply step |

The e-mail address of a person stays in the registry. The kit never puts it into a namespace, an IAM name, or a record. AWS keeps prompts and records under [its data protection terms](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/data-protection.html). Not verified: whether a CloudTrail record holds the text of a search query.

## Where to read more

| You want to | Page |
| --- | --- |
| <a id="provisioning-a-person"></a><a id="key-handoff"></a><a id="global-submit-by-the-owner"></a><a id="the-interactions"></a>Follow each step of the shared memory with its rights: add a person, hand over a key, recall, propose, review, purge, offboard | [The interactions](shared-memory-interactions.md) |
| <a id="the-policy-rules"></a><a id="threat-table"></a><a id="sources"></a>Check the IAM rules, the example policies, the threats, and the sources | [The policy reference](shared-memory-policy.md) |
| <a id="the-behaviour-of-the-live-store"></a><a id="the-lag-of-the-list-index"></a><a id="the-store-keys"></a><a id="verified-by-the-live-proof"></a><a id="not-verified"></a>See what the real store showed, and what nobody tried | [The live proof](shared-memory-live-proof.md) |
| Set up the module in Pi | [Set up AgentCore Memory](guides/memory-agentcore.md) |
| Run the registry script | [AgentCore memory admin](../packages/agentcore-memory-admin/README.md) |
