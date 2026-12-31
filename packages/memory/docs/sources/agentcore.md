# AgentCore Memory as a source

An AgentCore source shows long-term records of Amazon Bedrock AgentCore Memory in [the memory viewer](../../README.md). One entry is one record of a namespace. A namespace is a path such as `/shared/`. The viewer only reads, unless you turn on [the review](#review). Not verified: a read or a sign-in with a real AWS account.

## The entry in the settings file

1. Get a profile in `~/.aws/config` that can read the memory. See [the sign-in](#sign-in).
2. Do the steps of [Add a source](../add-a-source.md#add-a-source) with an entry such as this one. Its names are invented. Name each namespace that you want to see:

```json
{
  "sources": [
    {
      "id": "agentcore",
      "type": "agentcore",
      "mode": "live",
      "memoryId": "ExampleMemory",
      "region": "us-east-1",
      "profile": "example-person-alice",
      "namespaces": [
        { "namespace": "/shared/", "label": "Shared" },
        { "namespace": "/actor/alice/", "label": "My own" }
      ]
    }
  ]
}
```

| Field | Meaning |
| --- | --- |
| `memoryId`, `region` | The ID of the memory and its AWS region |
| `profile` | The AWS profile for the reads. When it fails, the viewer takes no other login |
| `namespaces` | The namespaces to show: exact paths, or objects with `namespace`, `label` and an optional `group`. The namespaces of one `group` stand together below that name |
| `scope`, `actorId` | In place of `namespaces`: [a stage file](#take-the-namespaces-from-a-stage-file) and the person in it |
| `preload` | `true` reads each namespace when you open the source, so that each folder shows its count. That is at least one request for each namespace, and again after `refreshSeconds`. Default: `false` |
| `maxPages` | How many pages of 100 records the viewer reads of one namespace. Default: 10 |
| `refreshSeconds` | How long the viewer uses the records. Default: 300. With 0, each opening of a namespace reads again, and the records of the last read stay open to you |
| `timeoutMs` | The time limit of one request, with the sign-in. Default: 10,000 milliseconds |
| `maxSearchNamespaces` | How many namespaces one search asks. Default: 8. A note says how many it left out |
| `review` | [The review](#review) |

[The common fields](../add-a-source.md#the-settings-file) are `id`, `type`, `mode`, `name` and `description`.

A namespace starts and ends with `/`, and has only letters, digits, `_` and `-` between the slashes. The viewer refuses `*` and a placeholder such as `{actorId}`. When a path stands twice, the first label counts. The viewer does not check that a path in `namespaces` belongs to you or to a test memory: check it yourself. AWS decides what the profile can read.

## Sign-in

The viewer uses only the profiles that the entry names. It starts no login. servr gives it no `AWS_*` variable of your shell, so a key that you export there does not count. Do not write a key into the settings file.

The profile can use a helper program that renews your session. The kit has no such helper. With the helper `memory-signin.py` of the AgentCore memory explorer, an app outside the kit, the profile in `~/.aws/config` looks like this:

```ini
[profile example-person-alice]
region = us-east-1
credential_process = /usr/bin/python3 /opt/memory-signin/memory-signin.py credential-process --signin /opt/memory-signin/signin.json
```

Replace the name and the two paths. You need Python 3, the helper and your sign-in file. These facts about the helper are not checked, because it is not in the kit:

- It keeps the session in a cache folder for each profile. It refuses files with another owner or more than one hard link. Folders need the mode `0700` and files `0600`.
- With less than 900 seconds left, it renews the session and writes the cache. The explorer can renew it too.

The profile can have more rights than the viewer uses. The viewer reads, but that does not make the profile read-only.

## What goes out

| Request to AWS | When | Sends |
| --- | --- | --- |
| `ListMemoryRecords` | You open a namespace, or the source with `preload` | The memory ID and the namespace |
| `RetrieveMemoryRecords` | You search in this source | Your search text of up to 500 characters, the memory ID and the namespace |
| `BatchUpdateMemoryRecords` | You approve or reject a record | The IDs of the memory and the record, its event time, the old and the new namespace |

The overview, the list of the newest entries, the list of namespaces without `preload`, and the opening of one record send nothing. A search over all sources leaves AgentCore out until you select it. The records stay in memory only, never in a file or a log. After `refreshSeconds`, the viewer no longer opens them, but does not delete them. An open text stays. The helper program of the profile can send requests of its own.

## What you see

- A namespace shows `Load namespace · reads AWS` until you open it. After that it shows its count, `Empty`, `Partial`, `Denied` or `Failed`.
- `Partial` means that AWS has more records than `maxPages` allows. The count is then the lowest possible number. The source shows a total only when each namespace is fully read and not older than `refreshSeconds`.
- A search asks each namespace by meaning, for at most 20 records each. It does not count the records. When one namespace fails, the others still give results, and the page names the failed one.
- You can open only a record that the viewer has read. It keeps only the latest search of each namespace, until the list of that namespace loads. An expired record sends no request: open the namespace again. A record that you see can be older than your present rights.

## Take the namespaces from a stage file

This is for a team that keeps its people and projects in a stage file. The viewer then finds the namespaces of one person. In place of `namespaces`, write these two fields:

```text
"actorId": "alice",
"scope": { "kind": "stage-file", "path": "/home/me/memory-dev.yaml" }
```

The person must be active in the file. The stage must be `dev`, and the region must be the one of the entry. A field `namespaces`, also an empty one, turns this off.

| The person gets | Namespaces |
| --- | --- |
| Everyone | `/shared/` |
| Their own | `/actor/<actorId>/` |
| Each project with the person as a member | `/project/<projectId>/shared/` and `/project/<projectId>/proposals/<actorId>/` |
| Each project with the person as a maintainer | The proposals and the rejected records of each member, and of each person who left the team |
| The person is in `events` of the file | The namespaces of the memory strategies with their name in place of `{actorId}` |

The viewer does not list a namespace for one session, or one below the paths of this table. To see such a one, use `namespaces` and write all of them there. The viewer refuses the whole file for a YAML form that it does not know, a key that stands twice, an unknown field, or a member who is not active. [Who can read what in the shared memory](../../../../docs/shared-memory-security.md) explains the roles.

## Review

In a review, a person approves or rejects a proposed record. The viewer moves the record in AWS then. This is its only write, and only a source with the field `review` has it:

```json
{
  "id": "agentcore-review",
  "type": "agentcore",
  "mode": "live",
  "memoryId": "ExampleMemory",
  "region": "us-east-1",
  "profile": "example-reader",
  "review": { "profile": "example-reviewer" },
  "namespaces": [
    "/proposals/alice/preferences/",
    "/shared/alice/preferences/",
    "/rejected/alice/preferences/"
  ]
}
```

`review.profile` is a second profile in `~/.aws/config`. It must differ from `profile`, and it does only the moves. Limit its AWS role to moves between these three trees.

The records must have namespaces of this form. `<developer>` has 1 to 16 lowercase letters or digits. `<kind>` is `preferences`, `entities` or `events`:

| Button | Moves the record from | To |
| --- | --- | --- |
| **Approve** | `/proposals/<developer>/<kind>/` | `/shared/<developer>/<kind>/` |
| **Reject** | `/proposals/<developer>/<kind>/` | `/rejected/<developer>/<kind>/` |

An approved record is in the shared tree, where each person with access to it can read it. The viewer cannot move a record back.

1. Open a namespace below **Waiting for approval**, and open a record. A button shows only when its target is in `namespaces`.
2. Press **Approve** or **Reject**, then press the same button again within 6 seconds.

- The text and the event time of the record stay. A record without an event time gets the time of the move. There is no delete, no change of the text and no button for many records.
- The page has the sections **Waiting for approval**, **Approved** and **Rejected**. A `group` of yours wins over them.
- AWS can show a moved record at its old place for a short time. For 120 seconds, the viewer reads both namespaces again each time and hides the old copy.

## When it fails

[The messages of all sources](../add-a-source.md#when-a-source-shows-an-error) say what to do. For AgentCore also:

- **"The source is not configured correctly."** A field has a wrong form, the stage file is refused, or `review.profile` is the same as `profile`.
- **"No credential is available for this source."** The session of the profile ended. Sign in again with the program that made it, then open the namespace again.
- **"The service denied the read."** The profile cannot read this namespace. The other namespaces stay usable.
- **"The AgentCore namespace read failed."** AWS answered with another error, or with a record of sample data. After a failed read, the viewer forgets the records of this namespace.
- **"The source did not reply before the deadline."** The viewer asks one time for each request. A namespace with many pages can take longer than the page waits. The viewer reads on, so open the namespace again.
- **"The service denied the record move."** The review profile has no right for this move. The record did not move.
- **"The record move failed."**, or the message about the deadline after a move. The record can be at the new place. Open the namespace again and look where the record is, before you try again.
