# The login reference

For the steps, read [log in and change the login key](login.md).

## The key and its file

- The key is 32 random bytes, written as base64url. The user name is `admin`.
- servr writes a new key into the password system, reads it back, and compares it. Only then does it write the file with the hash.
- That file, the verifier file, is `~/.config/tenant-servr/admin-login.json` with mode 0600. It holds the user name, the scrypt parameters, the salt, the hash, the kind of store, the item, the creation time, and a generation ID. It never holds the key.
- The server checks the file at each request that needs the login, so a new key ends each session without a restart. With no valid file, it signs in nobody.
- The server never gets the key or a credential of a password system. The key is in no argument of a program, no output, and no log line.
- A first start that fails writes no verifier file. A store that takes the key but gives another value back counts as failed, and the message names the item.
- The verifier file and the file store are synced to the disk before and after each replace.

## What a new key does

`servr login rotate` first reads the present key from its item. With the setting `auto`, it uses the store that holds the key now and edits that item. It then adds the hash of the new key as the entry `pending` to the verifier file. While that entry is there, the server takes both keys and the sessions stay. After a good read-back, only the new key counts and each session ends.

A failed rotate after that point keeps the entry `pending`, so the key that the store holds works, whichever one it is.

`servr login rotate --fresh` reads no old item. The old key stays valid until the read-back of the new one.

## The password systems

`<host>` is the short host name.

| Store | Item | How servr writes and reads it |
| --- | --- | --- |
| `keychain` | An internet password: server `127.0.0.1`, the port, account `admin`, protocol `http` | `security -i` reads the command from standard input. `find-internet-password -w` reads the key back. |
| `bitwarden` | A Login item `tenant-servr admin (<host>)` in no folder, with the URI `http://127.0.0.1:<port>` | `bw create item` or `bw edit item <id>` from standard input. `bw get item <id>` reads it back. |
| `vault` | The KV field `key` at `kv/tenant-servr/<host>/admin` | `vault kv put -mount=kv ... key=-` from standard input. `vault kv get -field=key` reads it back. |
| `file` | `~/.config/tenant-servr/admin-key`, mode 0600 | The file itself |

With the setting `auto`, a store whose check fails is left out: a timeout, a program that does not start, or a `bw` with an old Node. One line names the reason. With a named store, the same failure exits with code 6.

### Bitwarden

- servr runs `bw` only when it is a native program or a direct Node script. A direct Node script has the first line `#!/usr/bin/env node` or an absolute path that ends in `/node`. servr then uses that Node, which must have version 20 or later. An older Node can throw away the stored keys of an unlocked session.
- servr does not run another file, for example a shell wrapper, because it can start an old Node itself.
- servr takes the session from `BW_SESSION`. When that variable is empty, it can read a cache younger than 12 hours: `$XDG_RUNTIME_DIR/tenant-credsync/bw-session`, or `/dev/shm/tenant-credsync-<uid>/bw-session` when `XDG_RUNTIME_DIR` is empty or unset. servr never writes this cache.
- The session goes to `bw` only in its environment.

### The environment of each program

Each program runs by its absolute path and gets only these variables:

| Program | Variables |
| --- | --- |
| Each | `PATH`, `HOME`, `USER`, `LOGNAME`, `LANG`, `LC_*`, `TZ`, `TMPDIR`, `XDG_CONFIG_HOME`, `XDG_DATA_HOME`, `XDG_CACHE_HOME`, `XDG_RUNTIME_DIR`, `SSL_CERT_FILE`, `SSL_CERT_DIR` |
| `bw` | Also `BW_SESSION`, `BITWARDENCLI_*`, `NODE_EXTRA_CA_CERTS`, `NODE_NO_WARNINGS`, and the proxy variables `HTTP_PROXY`, `HTTPS_PROXY`, `NO_PROXY`, `ALL_PROXY`, also in lower case |
| `vault` | Also `VAULT_*` and the proxy variables |

A Vault token helper that needs another variable, for example `SSH_AUTH_SOCK`, is not supported. Set `VAULT_TOKEN` in the shell that runs the `servr` command instead, with shell tracing off: `export VAULT_TOKEN=...`.

## The browser session

- A session ends 7 days after its last request, at a logout, and at a new key. It survives a restart of the server.
- On `127.0.0.1`, the cookie is `tenant_servr_<port>` with `HttpOnly`, `SameSite=Strict`, `Path=/`, and a `Max-Age` of 7 days. It has no `Secure` flag, because the server speaks plain HTTP there. The server sends it again at most once a day.
- On the public origin, the cookie has the `Secure` flag and `SameSite=Lax`, so a link from another site, for example the Herdr app, opens a page with the live session. Each write there still needs the exact public `Origin`.
- On HTTPS, the first successful `servr login rotate` changes the name to `__Host-tenant_servr_<port>`. The server then accepts and sets only that name on HTTPS. A browser takes a cookie with this prefix only with `Secure`, `Path=/`, and no `Domain`, as servr sends it. A rotate that is still pending keeps the present name.
- A public request with two values of the cookie name has no session. Spaces and tabs around each part of a `Cookie` field do not count.
- After 5 failed logins, the server refuses each login for 30 seconds with 429 and `Retry-After`. The local address and the public origin share one count, so failed logins on one also lock the other.
- The login form works without a script. After the login, the browser goes to the page that you asked for, if it is a path of this server. Else it goes to `/artifactr`. The log holds nothing that you typed.

### Logout

**Log out** is in the band of each page: the artifactr pages, the Memory section, and the Walkr page through servr or on the public origin. The Walkr page on its own port does not have it.

- On `127.0.0.1`, `GET /logout` ends the session. A request from another site or from a frame gets 403 and ends nothing.
- On the public origin, `GET /logout` only shows a page with the button **Log out**. The button sends `POST /logout`, which needs exactly one `Origin` equal to the public origin.
- The answer tells the browser to clear only the cache (`Clear-Site-Data: "cache"`). It ends no login of another site and removes no stored setting.

## Which pages need the login

- **Behind the login:** each page and each read or write that the next line does not name. Without a session, a page request goes to `/login` and then back to the page. A data, download, write, or pass request gets 401 with no data.
- **Outside the login:** `/login`, `/logout`, `/static/` and `/_app/` (files of the kit with no user data), only on the local address `/healthz` (it holds no data of the store) and `/events/v2` (it has its own token), and on the public origin the Walkr page, as [the public origin reference](proxy-reference.md#the-routes) says.

The commands `servr` and `artifactr` do not use the key. Each run of the server writes a new local token to `~/.local/state/tenant-servr/cli-token` with mode 0600. The commands send it in the header `X-Tenant-Servr-Token`, and only to a server whose process ID is the one of the state file. It is not the token of the event channel. The token is not valid for a public request.

On macOS, servr cannot check which user owns a connection. The pages still need the login there, but the check that Linux adds for the Memory section and the writes is missing.

## The session file

The server keeps the sessions in `~/.local/state/tenant-servr/sessions.json` with mode 0600, so a restart or an update ends none.

- The file holds the SHA-256 of each session ID, never the ID itself. A copy of the file opens no session.
- After a restart, a session can end up to one day earlier, because the server writes the file only at a login, a logout, and a new cookie.
- A new key ends each session also when the server is off at that moment.
- When the file is missing or refused, everybody must log in again. The server refuses a link, a file of another user, another mode than 0600, more than 1 MiB, and invalid JSON. It then writes one line to `server.log` and goes on.
