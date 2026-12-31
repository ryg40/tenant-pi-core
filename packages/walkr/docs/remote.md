# Open Walkr from another computer

By default, the Walkr server and its sessions are on the computer of the agent, and only a browser on that computer reaches the page. Choose the way that fits:

| You want | Way |
| --- | --- |
| Agents on one computer, sessions and pages on another computer, for example your desktop | [Remote mode](#remote-mode) |
| The page of the server in another browser of your own network, over plain HTTP | [Open the page from your network](#open-the-page-from-your-network) |
| An `https` address behind a reverse proxy with a login | [A public origin](#a-public-origin-behind-a-reverse-proxy) |
| One read-only page for the sessions of several computers | [The mirror](../mirror/README.md). No install step starts it. |

## Remote mode

In remote mode, the agents of this computer make their Compare and Feedback sessions on another computer, HOST, over SSH. The sessions are stored on HOST only.

### Turn it on

1. On HOST, install this version of Walkr or a newer one. HOST runs `walkr-compare` and `walkr-feedback` from its `PATH`, else from `~/.local/bin`.
2. Make sure that `ssh HOST` from this computer logs in with a key and without a prompt.
3. On this computer, save the host with `artifactr`, which comes with servr. From then on, `artifactr` also uses HOST. What is stored here stays here. Replace `HOST` with the SSH name of the other computer.

   ```sh
   artifactr setup --remote HOST
   ```

   The command writes the key `remote` to the servr config file: `~/.config/tenant-servr/config.json`, or `$XDG_CONFIG_HOME/tenant-servr/config.json` when `XDG_CONFIG_HOME` is an absolute path.
4. Check it with `walkr-compare list`. It prints the sessions of HOST.

`artifactr setup --local` turns remote mode off, also for `artifactr`.

The page address of `create` and `open` is the one that HOST prints. An address such as `http://127.0.0.1:<port>/...` works on HOST only, and a line on standard error says so. Remote mode gives you no address for your network. When HOST has a [public origin](#a-public-origin-behind-a-reverse-proxy), `url` is the public address, and only `localUrl` is for HOST.

### Commands in remote mode

- These commands run on HOST, each through one `ssh` call: `create`, `open`, `list`, `view`, `wait`, `received` and `outcome`, and for Feedback also `append`, `progress`, `patch` and `round`.
- `walkr-feedback relay` runs on this computer with its local queue folder. Each of its calls goes to HOST.
- `close`, `--help` and `--version` always run on this computer.
- `--here` as the first word runs one command on this computer, for example `walkr-compare --here list`.
- The standard output, the standard error and the exit code of HOST pass through unchanged. `walkr compare ...` and `walkr feedback ...` behave the same.
- This computer starts no Walkr server, sends no HTTP request and writes no session. Neither computer makes a [Sheprd link](server.md#sheprd-link-optional).

For each call, this computer first checks the words of the command, so a wrong word gets the usual refusal. It then runs `ssh` with `BatchMode=yes`, `ConnectTimeout=10`, `-T`, `-a` and `-x`. A request file goes on standard input, never into the command line. Each word is quoted for the shell of HOST, so a word such as `$(id)` stays text. HOST runs the command with `--here`, so it never forwards the call again.

`wait` holds one `ssh` connection for the whole wait. Its limit is the `--timeout` plus 60 seconds. Every other command has a limit of 60 seconds. When `ssh` ends but one of its child processes keeps the output open, the command waits 2 seconds more and then uses the output that arrived.

### When a remote call fails

| You see | Cause | What to do |
| --- | --- | --- |
| Exit 3 | `ssh` got no connection or lost it, did not run, was ended by a signal or reached its limit. Or HOST has no Walkr command. The message names HOST. | Nothing was written on this computer. Run `wait` again. A `create`, `outcome` or other write may have reached HOST, so repeat it with the exact same file and action ID. Both are safe. |
| Exit 1 with "Invalid Compare arguments." and a line that HOST needs a newer `walkr-compare` | The Walkr of HOST is older than remote mode. | Update Walkr on HOST. |
| Exit 1 that names the config file | The file cannot be read, is not a JSON object, or `remote` is not a plain SSH destination. This stops each command that would run on HOST, also on a computer that never used remote mode. A missing file or key means this computer. | Fix the file, or use `--here`. |

A failed call never falls back to this computer. `--here` does not repair it: it stores the session here, not on HOST.

For tests only: `SERVR_SSH_COMMAND` replaces the program `ssh`, as in `artifactr`. It is a command line in shell words, and `walkr-compare` prints a warning line when it is set.

## Open the page from your network

Warning: with `HUMAN_REVIEW_BIND=0.0.0.0`, each device of your networks can reach the server over plain HTTP. Only the secret in the page address protects the page, without the login of servr. Whoever has the address can read and answer every session, and delete archived ones.

1. Stop the server with steps 1 and 2 of [Start and stop](server.md#start-and-stop).
2. In the shell from which you later start the agent, set the three variables. Replace `desk.example` with the name or IP address by which the other computer reaches this one, for example the one that you use for `ssh`, and `4802` with a free port. The port is the same in both places.

   ```sh
   export HUMAN_REVIEW_BIND=0.0.0.0
   export HUMAN_REVIEW_PORT=4802
   export HUMAN_REVIEW_ALLOWED_HOSTS=desk.example:4802
   ```

3. In the same shell, run `walkr-compare --here open`. It starts the server and prints the address with this name. Open it on the other computer.
4. With servr, start servr again only now, because it does not pass the variables on.
5. Start the agent from the same shell. In a shell without `HUMAN_REVIEW_ALLOWED_HOSTS`, the commands print the loopback address.

After each stop, also after 45 minutes without use, repeat step 3 before anyone opens `/walkr`. In a new shell, do step 2 first. If step 3 prints a `127.0.0.1` address, restart at step 1.

## A public origin behind a reverse proxy

A reverse proxy on another computer receives the browser at an address such as `https://servr.example.org`. It sends each request through an SSH forward to the loopback port of servr and leaves the `Host` of the browser unchanged.

Warning: Walkr adds no login of its own on the public origin, and `/walkr` and the page are outside the login of servr. Every session is on this page. The proxy must have the entry guard, a private-network rule and a login, before you turn the origin on.

Warning: do not use a public origin on a Mac that you share with untrusted users. On macOS, a program of another local user can reach this page without the proxy, read sessions, submit answers and delete archived sessions.

1. Set up the proxy with its guard. In the kit, `packages/servr/docs/proxy.md` has the rules for the proxy, and `packages/servr/docs/proxy-reference.md` has the rule for the value and the routes of servr.
2. On the computer of the server, save the origin. Replace `ORIGIN` with your address, for example `https://servr.example.org`.

   ```sh
   servr setup --public-origin ORIGIN
   ```

   It writes the key `publicOrigin` of the servr config file. The old option `--walkr-public-origin` does the same.
3. [Restart servr and the Walkr server](server.md#start-and-stop), because both read the key at their start. Step 2 has made the change already. A value that does not fit the rule writes one line to `errors.log`, and the Walkr server then behaves as without the key.
4. Open `ORIGIN/walkr`.

`create` on this computer now prints `url` as `<public origin>/walkr#<session-id>`. This address holds no secret: `/walkr` redirects to the page, and the browser keeps the session ID. It works in a browser without a servr session. `localUrl` is the private address on this computer. `open` still prints the private address, and a Sheprd link gets the private one.

With `publicOrigin`, the bar of the page has the links of the servr sections and `Log out`.
The old key `walkrPublicOrigin` counts only when `publicOrigin` is absent. Then servr shows only the Walkr page on that host, and the bar has no such links. A `publicOrigin` that is not valid never falls back to the old key.

## Host and Origin rules

The server decides by the header `Host`, the address of the connection and, for some page writes, the header `Origin`. "Page routes" are the Compare and Feedback routes and the theme files `/theme.css` and `/theme.js`. A "page write" is `seen`, `submit`, `archive`, `restore` and `delete` of Compare, and `seen`, `expand`, `respond`, `splice`, `archive`, `restore` and `delete` of Feedback.

1. **Loopback `Host` with the port of the server.** The `Host` is `127.0.0.1`, `localhost` or `[::1]` with this port. From a loopback connection, it reaches every route, and only this way leads to `/health`. From any other connection, it reaches the page routes. Page writes have no Origin check.
2. **Loopback `Host` with another port.** The connection comes from loopback. It reaches the page routes, so a local program such as servr can pass the page on with its own `Host`. Unless case 3 also lets the request in, a page write with an `Origin` must name an HTTP origin with the host name and the port of the `Host`, else it gets 403. A write without `Origin` passes. This check comes after the check of the credential.
3. **A host of `HUMAN_REVIEW_ALLOWED_HOSTS`.** The `Host` is exactly one of the `name:port` values. It reaches the page routes from any connection. Page writes have no Origin check, unless case 4 also applies.
4. **The host of the public origin.** The `Host` is the public name, with the port only when the key names one, and the connection comes from loopback. The same rules hold when the request comes to the Walkr port directly.
   - It reaches the page routes. `/health` answers 403.
   - The agent token is never valid. The agent routes, for example `api/capabilities`, `api/page`, `POST api/sessions`, `received` and `outcome`, answer 401 also with the right token, or 404 through servr. A view gives no page path.
   - A page write needs an `Origin` equal to the public origin. No `Origin` or another one gets 403.
   - The policy of an HTML option names the public origin with `https` in `frame-ancestors`.
   - The page shows all sessions, as the local page does. The secret in the page address is valid for one run of the server. `/walkr` gives the new address after a restart.
5. **Every other request** gets 403 `Forbidden`.

The [A2UI socket](http.md#the-a2ui-socket) is stricter: it takes only a loopback `Host` with the port of this server from a loopback connection.
