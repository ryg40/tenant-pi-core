# The Walkr page in servr

servr passes the Compare page of Walkr through its own port, so the page also works through a port forward. Compare and Feedback share that page. [The Compare guide](../../walkr/docs/compare.md) says how to use the page itself.

## Open the page

Choose **Walkr** in the band or on the root page. `/walkr` starts the live Walkr server when none runs, and redirects your browser to the page on the port of servr.

The address of the page holds a secret. Whoever has it can read the sessions, submit picks, archive sessions, and restore or delete archived sessions. Do not share it. It is valid for one run of the live Walkr server, which stops after 45 minutes without use. A plain browser tab then needs a new address: open `/walkr` again.

### Get the address in a shell

`servr walkr-url [SESSION-ID]` prints the address of the page, or of one session, with its secret. It starts the live Walkr server when none runs, but it does not start servr. It always uses the Walkr server of this computer, also with a remote store.

| Exit code | Meaning | What to do |
| --- | --- | --- |
| 0 | The address is on standard output. | None |
| 2 | The session is unknown, or the ID is not valid. | Check the ID |
| 3 | The live Walkr server did not start in time, servr does not run, or servr runs from before the update. | Run `servr start`, or restart servr after an update |
| 4 | Walkr or Node is absent. | [Install Walkr](../../../docs/guides/walkr.md) |

The command stops waiting for Walkr after 20 seconds. The address is in no status output and no log. `server.log` shows each such secret as `<secret>`.

## When the page is refused

| Status | Cause | What to do |
| --- | --- | --- |
| 200 with a text | Walkr is not installed. | [Install Walkr](../../../docs/guides/walkr.md) |
| 403 | The request came from another site, or from an address that another program opened. | Choose the link **Open the Walkr page** on the text page, or type the address into the address bar |
| 403 | On Linux, the connection does not belong to the user of servr. | Use a port forward that logs in as that user |
| 503 | Another program may hold the port of the old Walkr record, or Walkr gave no address. | Look into `server.log` for the same reason, or run `servr walkr-url`. It has no such check and shows the error of Walkr. When no Walkr server of yours runs, first remove the old record `~/.human-review/server.json` |
| 503 `WALKR_CLOSED` on the page | No live Walkr server runs, or it has another protocol than servr. | Open `/walkr` again |

After an update that changes the protocol, update both packages, restart servr, and open `/walkr` again. It replaces an older live Walkr server. The [change log of Walkr](../../walkr/CHANGELOG.md) has the steps of protocol 14.

To restart servr, run `servr off` and `servr start`. With the [user service](user-service.md), use `systemctl --user start tenant-servr` in place of `servr start`.

## The checks of /walkr

`/walkr` gives the address only to a request that passes these checks, in this order. A refused request runs nothing.

1. **The headers (403).** `Sec-Fetch-Site` is absent, or it is one header with `none`, `same-origin`, or, only on the local address, `same-site`. An `Origin` or a `Referer` comes at most once. It names a loopback address with any port, or for a public request the public origin.
2. **The load (503).** At most 4 requests are in the next check at one time. One more is refused at once.
3. **The user (403).** On Linux, the TCP tables of the system must name the user of servr as the owner of the connection. servr also refuses when it cannot read that line. The read stops after 100000 lines or 1 second. On macOS, servr cannot make this check. The local address still needs the login of servr there. On the public origin, only the proxy guards the page.
4. **One at a time (503).** One request goes on. Another one waits for up to 20 seconds.
5. **The Walkr record (503).** The file `~/.human-review/server.json` can be left over from an earlier run, and another program can have taken its port. Walkr would send its token to that program. So servr goes on only when the program on that port is proven to be the recorded Walkr server:
   - On Linux, each listener on that port must belong to the recorded process. A listener of another process with the same port number refuses too, also when it listens only on IPv6 or on another network interface. This is a known limit: a healthy Walkr server is then refused as well.
   - On macOS, the answer of `/health` on that port must name the recorded process and a protocol that fits the record. This is a claim of that program, not a proof.
   - When nobody listens there, servr starts a new Walkr server. A record that cannot be read counts as no record.

   The check and the start are two steps. servr does not see a program that takes the port between them.

## What the pass sends

servr passes a request only when its method and its path are in one fixed list (`PASSED` in `server/walkr_front.py`):

- `GET`: the page, its frames, scripts, and styles, `/theme.css`, `/theme.js`, the files of [the Walkr app page](app-pages.md) below `/_walkr/compare/_app/`, the rows and the view of the sessions, and `/_walkr/compare/api/archive` with the archived sessions of both kinds.
- `POST` for Compare: `seen`, `submit`, `archive`, `restore`, `delete`.
- `POST` for Feedback: `seen`, `expand`, `respond`, `splice`, `archive`, `restore`, `delete`.

`delete` works only on an archived session. A path with a query never passes. After the login on the local address, another `GET` gets 404 and another `POST` gets 405. On the public origin, each of them gets 404.

- servr sends the method, the path, the body (up to 8 MiB), and the headers `Host`, `Origin`, the content type, the page token, `If-None-Match`, and `Accept-Encoding` unchanged. It gives back the status, the body, and the headers for the type, the policy, and the encoding. The live Walkr server decides each request.
- A request with an `Origin` that is not a loopback address gets 403. A public request may send only [the public origin](proxy-reference.md#the-routes).
- servr never sends the agent token of the Walkr record.
- The exchange with the live Walkr server has a limit of 10 seconds. The upload of the body from your browser does not count.
