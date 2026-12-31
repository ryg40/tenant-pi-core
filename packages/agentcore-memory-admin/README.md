# AgentCore memory admin

With this script, the owner of the shared AgentCore Memory [gives a person access](#add-a-person), [replaces a key](#replace-a-key), and [takes a person out](#take-a-person-out). From the private registry of the owner, it makes one IAM user, one inline policy and one config file for each person.

[The interactions](../../docs/shared-memory-interactions.md) explain what each step means for the people. [The reference](docs/reference.md) has every command, option, policy and refusal.

**The dry run comes first.** Without `--apply`, a command changes nothing. Only the coordinator, the agent session that works for the owner, runs the apply step. It uses the admin login of the owner, after the dry run and the owner's word.

## Before the first step

1. You need Node `>=24.0.0 <25`, and the AWS CLI to delete a key. In the root of the clone, install the AWS packages:

   ```sh
   npm --prefix packages/agentcore-memory-admin ci --ignore-scripts
   ```

2. Keep the private registry in a file outside every repository, with mode 0600. A good place is `~/.config/agentcore-memory-admin/registry.json`. It has the form of `registry.example.json`, with [the real ids and people](docs/reference.md#the-registry).

Run all commands in the root of the clone. Replace `<file>` with the path of the private registry, `<admin>` with the AWS profile of the admin login, and `<actorId>` with the id of the person.

To compare the registry with AWS, run `check`. It only reads, and ends with 1 when something differs:

```sh
node packages/agentcore-memory-admin/bin/registry.mjs check --registry <file> --profile <admin>
```

## Add a person

1. In the registry, add the person with the status `active`, and add the id to `members` of only the projects that this person may join, and to `maintainers` of only those that the person may also maintain.
2. Do the dry run. It makes no AWS call, also with `--profile`:

   ```sh
   node packages/agentcore-memory-admin/bin/registry.mjs provision --registry <file> --person <actorId>
   ```

   Read the plan, the namespaces in the policy, and the projects in the person config. Above [the size limit](docs/reference.md#the-size-of-a-policy), the command stops.
3. After the owner's word, do the apply step:

   ```sh
   node packages/agentcore-memory-admin/bin/registry.mjs provision --registry <file> --person <actorId> --apply --profile <admin>
   ```

   It creates the user `pi-memory-person-<actorId>` without console access, the policy, the tags, and one access key. It prints the paths of the key file and of the person config, never the key. It changes only what differs, and makes no second key. It refuses a user with another inline policy. After a failure, first [look for a new key whose secret was not saved](docs/reference.md#the-key-file).
4. [Hand over the key](#hand-over-the-key).

## Hand over the key

Warning: who has the key can read everything that this person reads, and can write proposals in the name of the person. The key of a maintainer can also move and change the records of each project that the person maintains. Give it only to that person.

Do the steps of [the key handoff](../../docs/shared-memory-interactions.md#key-handoff): the copy in Bitwarden, one Bitwarden Send, the password by voice, and the removal of the key file. In addition:

- When the apply step wrote a config file, send it too. It has the line `"profile": "pi-memory-person-<actorId>"`.
- A maintainer adds `ledgerPath` to the config, or keeps [the default](../agentcore-memory-core/README.md#the-review-ledger).

## Change the projects or renew a policy

A user that exists keeps the old policy until you apply the new one. That also holds when a new version of the kit renders another policy. `check` then reports the difference.

**For a person:**

1. In the registry, change only the projects where the right changes. This alone changes no right in AWS.
2. Do steps 2 and 3 of [Add a person](#add-a-person). A person who has a key gets the new policy, but no new key and no new config.
3. When a project or a role changed, print the new config and give the person its `projects`. The output has the real memory id, so do not paste it into the tracker:

   ```sh
   node packages/agentcore-memory-admin/bin/registry.mjs render --registry <file> --person <actorId> --show-values
   ```

**For the submit identity or the worker identity**, no command renews the policy alone. The only way is the whole [migration](#migrate-the-old-owner-namespace), which also deletes and moves records.

## Replace a key

Both keys work from step 2 until step 4. For a stolen key, do step 4 before step 3. For a maintainer, also check [the records of the project](../../docs/shared-memory-policy.md#threats).

1. Do the dry run. It makes no AWS call:

   ```sh
   node packages/agentcore-memory-admin/bin/registry.mjs rotate --registry <file> --person <actorId>
   ```

2. After the owner's word, do the apply step. It creates a second key in a new key file, and prints the command that deletes the first one. It refuses a user that does not have exactly one key, so do not delete the old key first:

   ```sh
   node packages/agentcore-memory-admin/bin/registry.mjs rotate --registry <file> --person <actorId> --apply --profile <admin>
   ```

3. [Hand over the key](#hand-over-the-key). The person keeps the config.
4. Run the printed command.

### Delete a key at once

1. List the keys of the user. Between steps 2 and 4 of [Replace a key](#replace-a-key), there are two:

   ```sh
   aws iam list-access-keys --user-name pi-memory-person-<actorId> --profile <admin>
   ```

2. Choose the keys to delete:

   - **A stolen key.** Compare its AWS account, user name and exact id with the login and the list. Delete only this key: the other one can be its replacement. When you cannot tell which one was stolen, delete both.
   - **A person leaves at once.** Delete all keys of this user.

   Warning: a deleted key gives no access any more, and it does not come back.
3. After the owner's word, run this once for each chosen id, in place of `<key id>`:

   ```sh
   aws iam delete-access-key --user-name pi-memory-person-<actorId> --access-key-id <key id> --profile <admin>
   ```

4. List the keys again. For a person who leaves, repeat step 3 until there is none, and make no new one: do not run `provision --apply`.

Only for a person who stays and has no key, the apply step of [`provision`](#add-a-person) creates a new key and config. `rotate` refuses a user without a key.

## Offboarding, purge and migration

These steps delete records. Each one lists exact namespaces only: a record in a path below them is not found. [The list can be late](#the-lag-of-the-list-index).

### Take a person out

Warning: the apply step lists the private records, the open proposals and the rejected records of the person again. It deletes all that it finds, also a record that the dry run did not show. There is no undo. For a lost key, [replace the key](#replace-a-key) instead.

Each key keeps all its rights until the records are gone. When access must end at once, first [delete all keys of the user](#delete-a-key-at-once). The apply step works without one.

1. When the person is the last maintainer of a project, first [give a successor the right](#change-the-projects-or-renew-a-policy): the registry, the policy and the config. Both steps look for another maintainer only in the registry, not in AWS.
2. The person and everybody else stop writing these records. Five minutes later, do the dry run with the admin profile. It lists the namespaces, the records, the user, the number of its keys and the names of its inline policies:

   ```sh
   node packages/agentcore-memory-admin/bin/registry.mjs offboard --registry <file> --person <actorId> --profile <admin>
   ```

   Read the records to delete. A record stays only when it also names a namespace outside `/actor/<actorId>/` and the person's proposals and rejected records in each project. Copy what the team still needs.
3. After the owner's word, do the apply step:

   ```sh
   node packages/agentcore-memory-admin/bin/registry.mjs offboard --registry <file> --person <actorId> --apply --profile <admin>
   ```

   It deletes the records, then the keys, the inline policy and the user. Last, it changes the registry file: the status becomes `offboarded`, and the person leaves every list. It refuses before the first delete when the user has [something that the script never creates](docs/reference.md#what-an-apply-step-refuses). When a record cannot be deleted, it stops before it changes IAM.
4. Wait five minutes and do the dry run again. It must list no record to delete.
5. Look for records in [deeper paths](../../docs/shared-memory-interactions.md#offboarding), for example `/actor/<actorId>/notes/`. They stay.

### Purge rejected records

1. Do the dry run. It lists the namespace `/project/<projectId>/rejected/<actorId>/` of each person of the registry, also of offboarded ones, with the count, and the id, the person, the date and the first line of each record:

   ```sh
   node packages/agentcore-memory-admin/bin/registry.mjs purge --registry <file> --project <projectId> --profile <admin>
   ```

   For one person only, add `--person <actorId>` here and in step 2. A person outside the registry is in the list only with this option.

   Warning: the next step lists again and deletes all that it then finds, for good.
2. After the owner's word, do the apply step. When a record also names a namespace outside the rejected ones of the project, or with `--person` of this person, it refuses and deletes nothing:

   ```sh
   node packages/agentcore-memory-admin/bin/registry.mjs purge --registry <file> --project <projectId> --apply --profile <admin>
   ```

3. Wait five minutes and do the dry run again. It must list no record.

### Migrate the old owner namespace

This step moves the records of `/owner/<actorId>/` once to the same path below `/actor/<actorId>/`. It is also the only way to renew the policies of the two service identities. A new store does not need the move.

Run it only after the person user of the owner works in Pi: the new policy of the worker identity no longer reads `/owner/<actorId>/`.

1. Do the dry run with the id of the owner. For each path below `/owner/<actorId>/`, add an option `--old-namespace`, for example `--old-namespace /owner/alice/notes/`. Without it, such a path is not listed and not moved. For the smoke record, a test record in `/shared/`, add `--smoke-record-id <id>`:

   ```sh
   node packages/agentcore-memory-admin/bin/registry.mjs migrate --registry <file> --owner <actorId> --profile <admin>
   ```

   Read the records to delete, to move and to keep, and the two new policies.

   Warning: the next step lists again and deletes all that it then finds in `/shared/livecheck/` or `/owner/<actorId>/livecheck/`, and the smoke record that you name. Only a namespace outside these two saves a test record.
2. After the owner's word, do the apply step with the same options:

   ```sh
   node packages/agentcore-memory-admin/bin/registry.mjs migrate --registry <file> --owner <actorId> --apply --profile <admin>
   ```

   It deletes the test records, moves each other record that has only one namespace, and then renews each policy that differs: it makes a new default version and deletes the old one. See [what the move writes](docs/reference.md#the-move-of-the-migration) and [the refusals](docs/reference.md#what-an-apply-step-refuses).
3. Wait five minutes and do the dry run again. It must list no record to delete or to move.
4. In [the ledger of the submit script](../../docs/guides/memory-submit.md#submit-reviewed-records), a moved record keeps its old namespace. The script refuses an update of it. Use a new source URI.

### The lag of the list index

After a write, a list of the store is some minutes behind. The texts of the kit say one to five. [The live proof](../../docs/shared-memory-live-proof.md#the-lag-of-the-list-index) measured about two at most, so the upper bound is not verified. A step right after a delete or a move can list a record that is gone.

- **A delete of a record that is gone** counts as done. The output says `<n> record(s) were gone already (error code 404); counted as done`.
- **Any other failed delete, and any failed move**, stops the step before the next batch. The output names the id, the error code and the message of each failed record. Wait five minutes and run the step again.

## The rendered policies

[The table of the statements](docs/reference.md#the-rendered-policies) says what each identity may do. A new policy counts only after you [apply it](#change-the-projects-or-renew-a-policy).

### The size of a policy

A person with many projects can go above [the limit of IAM](docs/reference.md#the-size-of-a-policy).
