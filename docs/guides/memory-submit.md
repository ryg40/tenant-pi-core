# Send reviewed records to AgentCore Memory

`scripts/memory_submit.py` sends reviewed records to AgentCore Memory. It does not touch the local stores.

Warning: the owner review is a required gate, and `--send` records the operator's decision to cross it. Remove anything that the owner does not approve for AWS storage.

Warning: dry-run output includes the start of each record. Pending ledger entries contain the full pending text.

## Submit reviewed records

Run the commands in the clone. You need an AWS CLI version with `batch-create-memory-records` and `batch-update-memory-records`. The script uses the AWS login of your shell. It needs no boto3.

1. Distill only the facts needed for recall into a private [candidate file](#the-candidate-file).
2. Have the owner review every source, namespace, and text.
3. Choose the values of both commands: the memory identifier, the region, one `--namespace-allow` for each namespace of the file, [the ledger](#the-ledger-of-sent-records) of this memory and region, and `--update` when the text of a recorded source changed.
   - The submit identity writes only `/shared/` and `/actor/{actorId}/`; see [the global submit by the owner](../shared-memory-interactions.md#global-submit-by-the-owner). For private records of the example person `alice`, add `--namespace-allow /actor/alice/`.
4. Preview the reviewed file with these values. It sends nothing and writes nothing. It prints one JSON line for each batch: with `--update`, creates and updates are separate lines. Check the operation, namespaces, count, sizes and text previews of **every** line: `--send` sends them all. Without a mode flag, the script also only previews:

   ```sh
   python3 scripts/memory_submit.py --dry-run --memory-id mem-EXAMPLE --region us-east-1 --namespace-allow /shared/ --ledger .local/memory-submit-ledger.json .local/reviewed-candidates.md
   ```

5. Only after the owner approves the file and its destination, send it: the same command with `--send` in place of `--dry-run`. After a change, do steps 2 to 4 again:

   ```sh
   python3 scripts/memory_submit.py --send --memory-id mem-EXAMPLE --region us-east-1 --namespace-allow /shared/ --ledger .local/memory-submit-ledger.json .local/reviewed-candidates.md
   ```

6. Keep the private ledger for later skips and updates.

To see the output for synthetic records, preview the sample `config/memory-candidates.example.md`.

**Records of the old namespace.** The one-time migration of the registry script moves the old records of `/owner/{actorId}/` to `/actor/{actorId}/` and deletes the test records. A submit ledger entry of a moved record still names `/owner/{actorId}/`. The script refuses that source with the namespace `/actor/{actorId}/`; use a new source URI.

## The candidate file

JSON input is a list of objects with exactly `source`, `namespace`, and `text`. Markdown input uses one `## ` section per record, with this exact header order:

```markdown
# Reviewed candidates

## Example title
source: wiki://example/notes/convention
namespace: /shared/

The reviewed text starts after the blank line.

Another paragraph belongs to the same record.
```

- A `## ` heading starts a new record, including inside quoted or fenced text. Do not use that form inside record text. The optional preamble is only a `# ` title. The section title is not sent.
- Each source must be a URI without credentials or whitespace, and occurs once in a candidate file.
- The namespace must match an explicit `--namespace-allow` value exactly. Namespace templates are not allowed here.
- A long record splits at paragraph borders into `<source>#part-<n>` ledger entries. A single oversized paragraph is refused. Split it first.

## The ledger of sent records

The default ledger is `.local/memory-submit-ledger.json`, relative to the working directory. It binds each source and part to its memory record, memory resource, region and namespace.

- **Place.** Use a separate ledger per resource and region. The script refuses paths in this repository outside `.local/`. The ledger and request files have mode `0600`. Keep an external ledger private and untracked too. Only one sender may use a ledger at once.
- **A repeated run** skips recorded parts. A recorded source keeps its identity when its text changes: `--update` updates recorded parts and creates new parts. A changed namespace or reduced part count stops for owner review. No old record is deleted automatically.
- **Expiry.** New records do not expire. Updates keep the expiry state.
- **After a failure.** Partial failures save successful IDs and return exit code 2. The next run skips those successes. The ledger journals each batch before sending. An uncertain response needs the same file, order and update mode for an exact retry. Do not edit pending batches by hand. A stale `.lock` needs owner inspection before removal.

Not verified: live AWS CLI output, service idempotency duration, record listing, or record updates. The offline tests never invoke AWS.
