# The public origin: values, routes, and checks

This page lists what servr accepts and answers when the key `publicOrigin` is set. [Show servr on your private network through a reverse proxy](proxy.md) has the steps and the rules for the proxy.

## The value of the key

Warning: do not set the key on a Mac that you share with untrusted users. [The steps](proxy.md) say why.

- `servr setup --public-origin ORIGIN` writes `publicOrigin`. `servr setup --no-public-origin` removes it. Both also remove the old key `walkrPublicOrigin`.
- The old options `--walkr-public-origin` and `--no-walkr-public-origin` do the same as the new ones.
- The value is exactly `https://NAME` or `https://NAME:PORT`. NAME is a DNS name, not an IP address and not a loopback name. PORT is from 1 to 65535 and is not 443. The value has no path, no query, and no user part.
- A value in the file that does not fit gives one line in `server.log`. servr then behaves as without the key.
- servr and the live Walkr server read the key only at their start.

A file with only the old key `walkrPublicOrigin` keeps the old scope. A public request then reaches only `GET /walkr` and the pass list of the Walkr page, with no login of servr, and each other route answers 404. The Compare page has no band there. `server.log` names the scope at the start. An invalid `publicOrigin` never falls back to the old key.

## Which request is public

A request is public when it comes from the computer of servr itself (a loopback peer) and has exactly one `Host` header equal to the public host. The header has the port only when the key has one.

- Two `Host` headers, or a `Host` that is neither loopback nor the public host, get 403.
- A public request never counts as a local client. The local token of the command line gets 401.

## The routes

Each route that is not in this table answers 404 with no data, also a route that a later version adds.

| Route | Answer for a public request |
| --- | --- |
| `/login`, `/logout` | Outside the login. `POST /login` and `POST /logout` need exactly the public origin in `Origin`. `GET /logout` shows the button **Log out** and ends no session. With an allowed Authentik login, `GET /login` redirects to its target. |
| `/`, `/artifactr`, `/artifactr/archive`, `/browse`, `/v/`, `/a/`, `/d/`, `/api/state`, `/api/v1/session`, `/api/v1/band/counts`, `/api/v1/artifactr/` | As on loopback, behind the login. |
| `/travelr`, `/configuratr`, and their reads below `/api/v1/` | As on loopback, behind the login. |
| The archive, restore, delete, and seen writes of Artifactr | As on loopback, behind the login. `Origin` must be the public origin. On Linux, the connection must belong to the user of servr. |
| `/memory/` and its reads | As on loopback, behind the login. An `Origin` must be the public origin. The review write `POST /memory/api/sources/<id>/review` answers 404. |
| `/static/`, `/_app/` | As on loopback, outside the login. |
| `GET /walkr` | Outside the login of servr: the login of the proxy guards it. After [its checks](walkr-page.md#the-checks-of-walkr), it redirects to the Walkr page with 303. `Origin` and `Referer` must name the public origin when they are there. |
| The `GET` requests of [the Walkr pass](walkr-page.md#what-the-pass-sends) | Outside the login of servr: the path of the page holds a secret. An `Origin` header is not needed. When it is there, it occurs once and equals the public origin. |
| The `POST` requests of the Walkr pass: `seen`, `submit`, `expand`, `respond`, `splice`, `archive`, `restore`, `delete` | Outside the login of servr. They need exactly one `Origin` header equal to the public origin (scheme, lower-case host, port). Else they get 403, and the live Walkr server gets nothing. The live Walkr server checks the page token. |
| `/healthz`, `/api/login`, `/events/v2` | 404 with the page "This address names no page of this server". They serve the command line and the desktop app on the computer of servr. |

The pages of the public origin have the same band as on loopback. The session cookie has the flags `Secure` and `SameSite=Lax`. See [the browser session](login-reference.md#the-browser-session).

## Links to a Walkr session

- `walkr-compare create` gives the link `<public origin>/walkr#<session-id>`. It needs no session of servr. The links of the band on that page do.
- Paste or type such a link into the address bar, or open it from a page of the public origin. A click on it in a page of another site gets 403. This check keeps the page secret from that site. Then open the link again in the address bar.
- An old address `/_walkr/compare/g/<secret>` fails after a restart of the live Walkr server. Open `/walkr` again.

The live Walkr server also checks the public host. See [the public origin of Walkr](../../walkr/docs/remote.md#a-public-origin-behind-a-reverse-proxy).

## The Authentik header

`publicAuthentikUsers` is a list of 0 to 16 user names, each with 1 to 150 visible ASCII characters. Another name cannot be in the list. An empty list lets no name pass. `servr setup` keeps the key.

A public request passes the login without a session cookie when all of these are true:

- It has exactly one `X-Authentik-Username` header.
- The value equals a name of the list, with the same upper and lower case.
- On Linux, the TCP tables name the user of servr as the owner of the connection, in the state `ESTABLISHED`. servr reads the tables one time for each connection.

Each other request needs the login with the key. That includes a loopback `Host`, a connection of another user, and a table that cannot be read. On macOS and other platforms, the header alone never signs you in.

- The header counts only with `publicOrigin`, not with the old key alone.
- At the start, `server.log` gets the line `Authentik login:` with the number of names, or `Authentik login off:` with the reason.

## Frames

| Page, for a public request | Who may frame it with the key `frameParent` |
| --- | --- |
| `/artifactr` | The origin of the key |
| `/`, `/login`, `/logout`, `/v/<slug>`, `/artifactr/archive`, `/configuratr`, `/travelr`, `/memory/`, and `/d/<slug>` | Nobody, as without the key |
| `/a/<slug>` | The public origin, as without the key |

- The value follows the rule of `publicOrigin`: one origin, no list, no wildcard, and no path.
- The value cannot be the public origin itself, because a script of a stored page could then frame the pages of servr.
- With a value that does not fit, `server.log` gets one line and no page opens to another site.
- The key changes nothing for a request on loopback, for a page of the live Walkr server, or for a check of `Origin`, `Sec-Fetch-Site`, the session, or a socket.
- In the frame, a link to a page that the frame may not show opens in a new tab.
- `servr setup` keeps the key.
