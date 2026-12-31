# The routes of servr

This page lists the addresses that servr answers, the rules of its writes, and the headers and caching of its answers. It is for a person who writes a client or checks what the server gives out. The JSON routes below `/api/v1/` have their full contract in [`api/openapi.json`](../api/openapi.json).

## Which requests servr accepts

servr listens on `127.0.0.1`. It accepts a request only from the same computer (a loopback peer) whose `Host` header has the name `127.0.0.1`, `localhost`, or `[::1]`, with any port. [The public origin](proxy-reference.md) is the other name that passes. Each other request gets 403. This rule stops DNS rebinding, and a port forward can still use another local port.

It answers `GET` and `HEAD`, the writes of Artifactr and Configuratr, and the requests that it passes to Walkr and Memory. [Which pages need the login](login-reference.md#which-pages-need-the-login) says what works without a session.

## The pages

| Path | Answer |
| --- | --- |
| `/` | The root page: one link for each section. |
| `/artifactr`, `/artifactr/archive` | [The list of the pages](web-app.md#the-artifactr-section) and the list of the archived pages. `/browse` redirects to `/artifactr`. |
| `/v/<slug>` | The viewer of one page. |
| `/a/<slug>` | The stored page itself. HTML goes out as stored. Markdown goes out as a page that draws the source in the browser. The query `theme` with the name of a theme, for example `theme=lavender-dark`, sets the theme of a Markdown page. Each other value counts as none. |
| `/a/<slug>?thumb=<key>` | The picture of the present version. An archived, missing, or older version gets 404. The browser can keep it for one year, but must ask again before each use. |
| `/d/<slug>` | The download of the stored file, unchanged, under its original name. A hidden name, a name that ends with a dot, and a name over 200 bytes become the slug with the extension of the type. Control characters go away. A name with characters outside letters, digits, `.`, `-`, and `_` also goes percent-encoded into `filename*`. |
| `/walkr` | A redirect to [the Walkr page](walkr-page.md). |
| `/memory/` | [The Memory section](web-app.md#the-memory-section). |
| `/travelr` | [The Travelr page](travelr.md). |
| `/configuratr` | [The Configuratr page](configuratr.md). |
| `/login`, `/logout` | [The login](login-reference.md#the-browser-session). |

## The data

| Path | Answer |
| --- | --- |
| `/healthz` | The facts of the process: `status`, `service` (`tenant-servr`), `pid`, `uid`, `schema`, `port`, `modules`, `pages` (as paths), `login`, and with Walkr `walkr`. Outside the login. `modules` always has `artifactr` and `travelr`. |
| `/api/state` | `state`, a hash that changes with each change of the store or of the retention, `count`, and `archiveState` for the archive. The answer can be up to 2 seconds old. |
| `/api/state/<slug>` | Also `artifact` with the `version` of the page, or `null` when the page is gone. The version is the time of the last change, then ` r<revision>` after a replace. |
| `/api/v1/session` | The signed-in user, the role, and the sections of `appPages`. |
| `/api/v1/band/counts` | The counts of [the badges of the band](web-app.md#the-badges), with the slugs of the new pages. A count that cannot be read is left out, and `walkr` is absent without Walkr. |
| `/api/v1/artifactr/items` | One page of the list. The query has `state=live\|archived`, `page`, `sort` (also `created`), `dir`, `group=repo`, `filter`, and `repo`. The live list also takes `view=gallery` and `new=1`. |
| `/api/v1/artifactr/changes?since=<state>` | What changed after a state value, and the slugs that left the store. The server keeps the last 8 values. An older one gives `reset: true`. |
| `/api/v1/travelr/...` | [The reads of Travelr](travelr.md#the-reads). |
| `/api/v1/configuratr/...` | [The reads of Configuratr](configuratr.md#the-reads-and-writes). |
| `/events/v2` | [The event channel](events.md) for a desktop app, with its own token. |
| `/_walkr/compare/...`, `/_walkr/feedback/...`, `/theme.css`, `/theme.js` | [The Walkr pass](walkr-page.md#what-the-pass-sends). |
| `/static/<file>`, `/_app/<file>` | The style and script files of the classic pages and of the app pages. Outside the login. |

The reads below `/api/v1/` need a sign-in and take only `GET`. Without a session they answer 401, not a redirect. They work on the local address and on the public origin. An older client can still send `cursor=<next>` to `items`. When the row of the cursor is gone, only the order by time from new to old goes on. Each other order gets `400 BAD_CURSOR`.

## The writes of Artifactr

`POST /api/archive/<slug>`, `/api/restore/<slug>`, `/api/delete/<slug>`, and `/api/seen/<slug>` have these rules:

- The request comes from the local address or the public origin, with an admin session, an allowed proxy login on the public origin, or the local token of the command line.
- It has exactly one `Origin`, equal to the origin of the server. `Sec-Fetch-Site` is absent or `same-origin`. No request from another origin passes.
- The body is one JSON object with `Content-Type: application/json` and exactly one `Content-Length` of at most 1024 bytes.
- On Linux, the connection must belong to the user of the server.
- `delete` works only on an archived page. Another page gets 409, and nothing is deleted.
- `seen` works only on a page outside the archive. It marks the page for the signed-in user and changes nothing else.

The body `{}` acts on the slug alone. The app pages also send `version` and `moveId` from the page that they show:

- When the page changed or moved since then, the answer is 409 with the code `CHANGED`. After an interrupted replace, the code is `REPLACE_INTERRUPTED`.
- A good archive or restore gives the new `moveId`, which the app uses for Undo. An empty ID means that this version has not moved.

[Configuratr](configuratr.md#the-reads-and-writes) has the rules of its own writes.

## What a stored page can do

A stored page is untrusted, so its answer has the policy `sandbox allow-scripts allow-popups allow-forms allow-modals allow-downloads` without `allow-same-origin`. Its script runs, but it cannot act as a page of servr. `frame-ancestors` names the host of the request, so only a page of this server can show it in a frame. A download has an empty sandbox.

The list and the viewer allow only scripts, styles, frames, and requests of the server itself, and no inline script. Each value of `meta.json` is escaped. Only the login page can send a form, and only to servr.

## Headers and caching

| Answer | `Cache-Control` |
| --- | --- |
| The classic pages | `private, no-cache` |
| The app pages | `no-cache` |
| Login, logout, stored pages, downloads, and each answer that renews a session | `no-store` |
| `/static/<file>?v=<hash>` and `/_app/immutable/` with the present version | One year, `immutable` |
| Another version of `/static/`, and the other files of `/_app/` | `no-cache`, for `/static/` with an `ETag` |

- An HTML answer has `Cross-Origin-Opener-Policy: same-origin-allow-popups` and, except for a stored page, a `Permissions-Policy` that blocks the camera, the microphone, the location, and other unused features. Only servr itself can write to the clipboard.
- A JSON answer has `Cross-Origin-Resource-Policy: same-origin`. `/a/` and `/static/` do not, so that a page in a sandbox can load its files.
- Chrome keeps no copy of the static files that a stored page loads, so they come in full each time.

### Back and Forward

After **Back** or **Forward**, a browser can show a page from its own cache. The page therefore stays hidden until servr confirms the session. Open dialogs and the title of the tab stay hidden too.

- Without a session, the browser goes to `/login` and after the login back to the page.
- Without an answer in five seconds, the page stays hidden. An app page shows a message with **Try again**, and a classic page shows a link to load it again.
- When the script of this check does not load, a classic page shows only a short message and that link. With JavaScript off, there is no check.
