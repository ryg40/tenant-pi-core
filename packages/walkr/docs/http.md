# HTTP interface

This page lists the routes of the Walkr server, who may call them, the policy of the option frames, and the A2UI socket.

The Compare routes stand below `/_walkr/compare/`, the Feedback routes below `/_walkr/feedback/`. They refuse query strings. [Host and Origin rules](remote.md#host-and-origin-rules) says which addresses the server accepts. The script and style files of the page stand there too and are not listed. The only other paths are `/theme.css`, `/theme.js` and `/health`.

## Credentials

The header `x-human-review-token` holds one of two credentials:

- **Agent**: the token of `server.json`. It makes and reads sessions, confirms the receipt and saves the outcome. It cannot submit, mark a session as seen, archive, restore or delete.
- **Page**: the token of the private page. It reads every session of the root and sends the answers of the owner. There is no page for one session only. It cannot send a write of the agent.

The agent passes the page address on to you, so it can reach the page credential. This split guards against mistakes, not against a hostile or steered agent. The content of an option is untrusted and can try to steer the agent.

## Compare routes

| Route | Credential | Purpose |
| --- | --- | --- |
| `GET api/capabilities` | Agent | `{ compare: 1, rootId }` |
| `GET api/page` | Agent | The private page path of this server run |
| `POST api/sessions` | Agent | Creates a session. Returns the page path with the session ID as the fragment. |
| `GET api/sessions` | Agent or page | The sessions that are not archived, oldest first |
| `GET api/sessions/<id>` | Agent or page | One record |
| `GET api/history` | Agent or page | `{ rows }`: one row for each Compare and Feedback session that is not archived, in the order of [the session list](compare-page.md#the-session-list). A row has `ref` (the session ID), `type` (`compare` or `feedback`), `title`, `time` and the fields of the session list. A record that cannot be read gives a row with `error` and `state`. The mirror adds `readOnly: true`. |
| `GET api/archive` | Agent or page | The same rows for the archived sessions |
| `POST api/sessions/<id>/seen` | Page | `{}`. Saves the first look. |
| `POST api/sessions/<id>/submit` | Page | `{ actionId, pick, comments?, note?, nextRound?, pickr? }`, see [The result](compare-reference.md#the-result) |
| `POST api/sessions/<id>/archive` | Page | `{}`. A repeat answers with `replay: true`. |
| `POST api/sessions/<id>/restore` | Page | `{}`. A repeat answers with `replay: true`. |
| `POST api/sessions/<id>/delete` | Page | `{}`. Deletes an archived session for good. A session in the list gets 409 `INVALID_TRANSITION`. Each later call for the session gets 404. |
| `POST api/sessions/<id>/received` | Agent | `{}`. Saves `receivedAt` one time and returns `{ receivedAt, replay }`. An open session gets 409 `INVALID_TRANSITION`, the page credential 403. |
| `POST api/sessions/<id>/outcome` | Agent | `{ actionId, summary }`, once, after a submitted result |
| `GET g/<capability>` | None, the address holds the secret | The page |
| `GET a/<capability>` | None, the address holds the secret | [The A2UI socket](#the-a2ui-socket) |
| `GET o/<capability>/<id>/<optionId>` | None, the address holds the secret | One HTML option, for its frame and its preview |
| `GET o/<capability>/<id>/next/<roundId>` | None, the address holds the secret | The HTML `preview` of one next round |

## Feedback routes

| Route | Credential | Purpose |
| --- | --- | --- |
| `GET api/capabilities` | Agent | `rounds: 1` and `pickr: 2`, among others. A server with `pickr: 1` takes marks on component previews only: restart it after an update. |
| `GET api/page`, `POST api/sessions`, `GET api/sessions`, `GET api/sessions/<id>` | As for Compare | As for Compare |
| `POST api/sessions/<id>/` with `append`, `progress`, `patch`, `round`, `received` or `outcome` | Agent | The writes of [the commands](feedback-reference.md#commands). servr passes none of them on. |
| `POST api/sessions/<id>/` with `seen`, `expand`, `respond`, `splice`, `archive`, `restore` or `delete` | Page | The writes of the owner. `splice` takes the kinds `request`, `pick` and `end`. |
| `GET o/<capability>/<id>/<item-id>/preview` | None, the address holds the secret | The current HTML preview of a `component`. In a Splice session, the last part is `proof-<round>`. |
| `GET o/<capability>/<id>/<item-id>/<option-id>` | None, the address holds the secret | The current HTML overview of an option. An option with the name `preview` still gives its own overview. |
| `GET o/<capability>/<id>/<item-id>/rounds/<round>/<preview or option-id>` | None, the address holds the secret | The same of an earlier round |

## The frames of HTML content

An HTML option of Compare runs no script, loads nothing from a network, sends no form and opens no frame. Its frame has `sandbox="allow-same-origin"`, never `allow-scripts`, so that [Pickr](compare-page.md#pickr) can read its parts from the page. The response has this policy:

`default-src 'none'; style-src 'unsafe-inline'; img-src data:; font-src data:; base-uri 'none'; form-action 'none'; sandbox allow-same-origin`

- In Feedback, the current `component` preview and the option overviews of an open item have the same frame and policy.
- Every other frame has `sandbox=""` and the same policy with a plain `sandbox`, so it has an origin of its own: the small preview of a card or a next round, an earlier round, and an overview of an answered or Done item.
- The policy also has `frame-ancestors 'self'` with the origin of the request, so only the page of this server frames the content. The named origin is for Servo 0.8, the engine of Sheprd, which compares `'self'` with the origin of the sandbox.
- The page shows text that it reads from a frame only through `textContent`, and cuts it at a limit.
- Before Pickr attaches to a frame or saves a mark, it compares the address of the loaded document with the registered address. Only the fragment may differ. On a difference, it saves nothing.

The sandbox does not stop a link. While Pickr is off, a link in a frame can move that frame to another path of the same server, because the page has `frame-src 'self'`. This holds for every HTML frame of Compare and Feedback.

Warning: do not open the address of an option, a preview or an overview in its own tab. A link there moves the tab, and the page that opens is outside the policy and can send network requests.

## The A2UI socket

`GET /_walkr/compare/a/<capability>` upgrades to an RFC 6455 WebSocket (`Sec-WebSocket-Version: 13`, no extension, no subprotocol). A local panel can draw the decision surface of each open Compare session and send the submit of the owner.

- **What it shows.** On connect, the server sends one A2UI v1.0 `createSurface` for each open session outside the archive, newest first. The `surfaceId` is the session ID, at most 64 characters. The surface is the [decision panel](development.md#the-decision-panel) with its size limits, and one more `Text` bound to `/status` for errors. While a socket is open, one shared check reads the list once a second. Within 2 seconds, a new or restored open session gets `createSurface`, and a submit, archive or removal gives `deleteSurface`. After that, the surface needs a new `createSurface` before any update.
- **Local only.** The connection comes from loopback, and the `Host` is loopback with the port of this server. The server refuses each other `Host`, also an allowed host and the public one, `HUMAN_REVIEW_HOSTED=1`, the mirror, a query, a fragment, and any `Origin` header. The refusal is a plain HTTP error and never reaches the request handlers.
- **Rights.** `<capability>` is the secret of the page address `g/<capability>`, compared in constant time. A wrong one gets the same 404 as a wrong page address. The socket can submit, and nothing else. The agent token is not valid here.
- **Submit.** A `submit` action runs the same function as the submit route, with no comments and with `context.sessionId` equal to the surface ID. When it is accepted, or the session was submitted already, the server sends `deleteSurface`. A refused submit, an unknown action name or a malformed action for a live surface sends one `updateDataModel` with the error at `/status`, and the user can try again. An unknown surface ID, or a malformed frame with no live surface, closes the socket with 1008.

| Limit | Value |
| --- | --- |
| Open sockets | 4. A fifth upgrade gets 503. |
| Handshake | 10 seconds |
| Send queue of a socket | 1 MiB. A slower client is closed with 1008. |
| Live surfaces of a connection | 8 |
| One frame of the server | 4 new surfaces, 8 messages and 64 KB of UTF-8, checked with `checkA2uiMessages()` before it is sent |
| One frame of the client | 16 KiB, masked text with `FIN`. A larger one closes with 1009 before the server reads its content. Binary, continuation, fragmented and unmasked frames close with 1003 or 1002. |

An open socket counts as use of the server, so it does not stop when idle. A stop of the server closes each socket with 1001.
