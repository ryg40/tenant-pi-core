# Maintain the memory viewer

This page is for a person who changes the code of `packages/memory`. [The package page](../README.md) is for users. A standalone run has a login of its own.

## The files

| Path | Content |
| --- | --- |
| `server.mjs` | The start. The comment at its top has the flags of the child mode and of a standalone run |
| `lib/hub.mjs` | The overview, the newest entries and the search over several sources. It gives each source 12 seconds for one operation |
| `lib/adapters/` | One adapter for each type of source, and the sample adapter. `base.mjs` has the interface |
| `lib/localindex.mjs`, `lib/files.mjs` | The index in memory and the file reader of the local sources |
| `lib/agentcore-scope.mjs` | The namespace rules of a stage file, taken over from the AgentCore memory explorer. It imports nothing from there |
| `lib/web.mjs` | The check of the `Host`, the secret of the parent, the headers and the JSON API |
| `lib/config.mjs` | The settings file and the files with a login |
| `ui/` | The page, without a framework and without `innerHTML`. [The design](design.md) explains it |
| `sample/` | Invented records for the sample mode |
| `tests/` | The unit tests. `tests/browser/` has a browser check by hand for a standalone sample server |

`server/memory_front.py` of `packages/servr` starts `node server.mjs --child`. It writes the secret to the standard input of the child and sends it in the header `X-Tenant-Servr-Parent` with each request, also for the health check. The child ends when its standard input closes, so it never runs without servr. The page uses relative addresses, so it works below `/memory/` and at `/`.

## Check a change

In a new clone, first run `npm ci --omit=dev --ignore-scripts` in `packages/memory`. You need Node 24 and, for the okknow tests, OpenSSL. From the root of the clone:

```sh
cd packages/memory
node --test 'tests/*.test.mjs'   # the unit tests; they need no network
node check-readonly.mjs          # the read-only guard
```

Keep the quotes: Node must expand the pattern. `node --test tests/` does not find these tests.

For work on the page, start a sample server without servr and without a login. Stop it with Ctrl-C. `--no-auth` works only on a loopback address:

```sh
node server.mjs --sample --no-auth --port 8795
```

Memory content is private. Use only the invented records of `sample/` in a test, a picture or a document, and no real login in a test. The tests use local servers and a false AWS client. They reach no live server, and no test reads a real AWS profile.

## Rules for the code

- **Read-only.** `check-readonly.mjs` refuses a write call in the code. `lib/adapters/agentcore-review.mjs` is the only exception. Add no other write.
- **Errors.** `publicError` in `lib/model.mjs` sends only fixed sentences to the page, never the text of a server, a path or a login.
- **The review route** is `POST /api/sources/<id>/review` with `{ "id": "<item id>", "decision": "approve" }`. A browser sends a Basic login by itself, also for a request that another site starts. So the route needs the JSON content type, the header `X-Tenant-Memory-Action: review`, an `Origin` that equals the `Host`, and `same-origin` in `Sec-Fetch-Site` when that header is there.

## How the adapters read

- **Local files.** At most 16 file operations run at a time. A reload checks the access, time, size and identity of each file, and parses only what changed. It skips a file only for `EACCES`, `EPERM`, `ENOENT`, a path outside the root or a path that is no file, and a folder only for the first three. Any other error fails the reload and keeps the old index.
- **Hermes.** The database is read again when `sessions.db`, its `-wal` or its `-shm` file changes. The second try with `immutable=1` runs only when SQLite cannot open the file or write beside it, not for a damaged file.
- **okknow.** Each action starts an MCP session, sends `notifications/initialized`, passes `mcp-session-id`, and closes with `DELETE /mcp`. A failed close does not change the result. The adapter accepts JSON and an open event stream. The list of a folder must have English month names, and other lines are ignored. A reply for another `docName` is an error, and HTTP 404 is a missing page. Never use the container port of OpenKnowledge without its login.
- **AgentCore.** Reads of one namespace run one after the other, and equal list reads share one request. The deadline of the hub does not cancel a load. A record ID that starts with `sample-` fails the namespace.
- **OpenViking.** A recursive `ls` ends three levels below its address (`RECURSIVE_DEPTH`), also with `has_more=false` and with a larger `node_limit`. So the adapter lists the deepest folders again when a reply reaches that depth, for example for `events/<year>/<month>/<day>/`. It asks for 1,000 entries a page and makes at most 200 calls (`MAX_TREE_CALLS`) for one refresh. An empty or repeated page with `has_more=true` is an error. A folder that is gone counts as empty, but a missing root fails. Two callers share one running refresh. The note about a partial count stays until a complete refresh. The search asks for level 2, the whole files. A test checks the exact set of five routes. The OpenViking repository describes the API below `docs/en/`.
