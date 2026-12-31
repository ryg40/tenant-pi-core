# Show servr on your private network through a reverse proxy

A reverse proxy on another computer can show all of servr at one address, for example `https://servr.example.org`. This page has the steps, the rules for the proxy, and an example for Caddy. [The public origin reference](proxy-reference.md) lists each route and check. To read the pages from one other computer only, a [port forward](../README.md#open-the-pages-from-another-computer) needs none of this.

The **public origin** is that one address. The name is the name of the setting. It does not mean the open internet: the proxy must let in only your private network and must have a login of its own.

Warning: do not set `publicOrigin` or `walkrPublicOrigin` on a Mac that you share with untrusted users.

On macOS, servr cannot check which user owns a connection. A program of another local user can request the public Walkr page without the proxy, read sessions, submit answers, and delete archived sessions. The other protected pages still need the login of servr.

## What the proxy must do

Check these rules before you open the proxy to a browser. servr cannot detect a proxy that breaks the first one.

- **Host.** The proxy sends the `Host` header of the browser unchanged. A proxy that changes it to a loopback name makes each of its clients a local client. That client then reaches the local routes such as `/healthz` and `/events/v2`. This is forbidden.
- **Origin.** The proxy sends the `Origin` header of the browser unchanged and adds none of its own.
- **Entry guard.** The rule for the private network and the login of the proxy stand in front of the forward to servr. The Walkr page has no login of servr on the public origin. Whoever passes the proxy can read and answer your Walkr sessions and delete archived ones.
- **Client headers.** The proxy removes `Authorization`, the cookies of its own login, and the headers of its own login, for example `X-Authentik-*`. It sends no header of its login to servr, except the one of [the Authentik login](#use-the-authentik-login-of-the-proxy).
- **Cookies.** The proxy keeps the current session cookie of servr. Without it, no login holds. The safe form keeps only that cookie and removes each other one. servr reads no other cookie and passes none on.
- **SSH forward.** The proxy reaches the port of servr through an SSH forward, so the connection comes from the computer of servr itself. The forward must log in as the user that runs servr, because on Linux servr checks the owner of the connection. Without a limit in `authorized_keys`, the key of the forward can run every command of that user.
- **Nobody else on the forward.** On the proxy computer, the forward listens on `127.0.0.1` only, or on a Unix socket with mode 0600. No other user, container, or service of that computer may reach it, because servr takes each connection to it as one that passed the entry guard.
- **No access log.** Do not log requests of this site. The path of the Walkr page holds a secret, which changes at each start of the live Walkr server.
- **Answer headers.** The proxy keeps the policy headers and `Set-Cookie` of the answers. It does not rewrite `Content-Security-Policy` or `Referrer-Policy`, and it adds no `frame-ancestors` that opens a page to another origin. When it changes `Referrer-Policy` of the login page to `no-referrer`, the login gets 403. In Caddy, `?Referrer-Policy no-referrer` sets the header only on an answer that has none.

## Set it up

1. On the proxy computer, set up the SSH forward to the port of servr by the rules above. The example uses port 6791 of the proxy computer and port 6790 of servr.
2. Add the site to the proxy, with its private-network rule and its login. See [the Caddy example](#a-caddy-site).
3. On a Mac, first read the warning at the top of this page. On the computer of servr, run `servr setup --public-origin https://servr.example.org` with your address. Write the port only when it is not 443. The command refuses a value that does not fit [the rule](proxy-reference.md#the-value-of-the-key) and writes nothing.
4. Run `servr off`. It must also stop the live Walkr server, because both servers read the key only at their start. When it prints that it did not stop Walkr, that server keeps the old address:
   - With a `kill` command in the output, run that command, or wait until Walkr stops after 45 minutes without use.
   - With a `ps` command in the output, the process is not proven to be Walkr. The command shows what it is. Do not stop another program.
5. Run `servr start`. With the [user service](user-service.md), run `systemctl --user start tenant-servr` in its place.
6. Open the address in a browser, pass the login of the proxy, and log in to servr as `admin`.

Do steps 4 and 5 after each change of the key. A server that holds an older key refuses the public requests.

To close the public origin, run `servr setup --no-public-origin`, then steps 4 and 5.

## A Caddy site

Replace `servr.example.org` with your address and `6791` with the port of your forward. Replace `6790` in each cookie name with the port of servr. Put the login of your proxy at the marked place.

When you have made a new key since you installed servr, the cookie has another name. Read [the next section](#change-the-cookie-name-after-a-new-key) before you copy the example.

```caddyfile
servr.example.org {
    @outside not remote_ip private_ranges
    @cookie_refused expression `!{http.request.header.Cookie}.matches("^[ \\t]*[\\x21\\x23-\\x27\\x2A\\x2B\\x2D\\x2E0-9A-Z\\x5E-\\x7A\\x7C\\x7E]+=(?:[\\x21\\x23-\\x2B\\x2D-\\x3A\\x3C-\\x5B\\x5D-\\x7E]*|\"[\\x21\\x23-\\x2B\\x2D-\\x3A\\x3C-\\x5B\\x5D-\\x7E]*\")(?:[ \\t]*;[ \\t]*[\\x21\\x23-\\x27\\x2A\\x2B\\x2D\\x2E0-9A-Z\\x5E-\\x7A\\x7C\\x7E]+=(?:[\\x21\\x23-\\x2B\\x2D-\\x3A\\x3C-\\x5B\\x5D-\\x7E]*|\"[\\x21\\x23-\\x2B\\x2D-\\x3A\\x3C-\\x5B\\x5D-\\x7E]*\"))*[ \\t]*$") || {http.request.header.Cookie}.matches("(?:^|;)[ \\t]*tenant_servr_6790=.*;[ \\t]*tenant_servr_6790=")`
    # route keeps this order.
    route {
        respond @outside "Private network access only" 403
        # The login of your proxy goes here, for example a forward_auth block. It needs its own cookie, so the
        # cookie rules come after it.
        request_header @cookie_refused -Cookie
        reverse_proxy 127.0.0.1:6791 {
            header_up -Authorization
            header_up Cookie "^(?:.*?(?:^|;)[ \t]*(tenant_servr_6790=[A-Za-z0-9_-]+)[ \t]*(?:;.*)?|.*)$" "$1"
        }
    }
}
```

The example has no `header_up Host` line, because Caddy then sends the `Host` of the browser.

The two cookie rules keep one whole session cookie of servr and remove each other cookie:

- `@cookie_refused` removes the whole `Cookie` header when it is not valid by RFC 6265 or holds two values of the session cookie. More than one `Cookie` field is not valid either. Over HTTP/2, Caddy first joins the cookie fields of a browser into one, so they stay.
- `header_up Cookie` keeps the session cookie only when its whole value is letters, digits, `_`, and `-`.

Another cookie of the same site that is not valid in this form makes the proxy drop every cookie. You then cannot stay logged in to servr. servr itself also refuses a public request with two values of its session cookie.

## Change the cookie name after a new key

Warning: a proxy that filters cookies by the old name blocks each HTTPS session after the first new key.

The session cookie on HTTPS starts with the name `tenant_servr_<port>`. The first successful `servr login rotate` changes it to `__Host-tenant_servr_<port>`, and the name then stays.

At that first new key, replace `tenant_servr_6790` with `__Host-tenant_servr_6790` in both cookie rules, with your port. Do the same in the Authentik example.

## Use the Authentik login of the proxy

When the proxy asks Authentik for the login (`forward_auth`), that login can also count as the login of servr. You then log in one time. This works only when servr runs on Linux. First do [the setup](#set-it-up).

Accepted risk R2: a process of your own user can connect to the port of servr, send the public host and the header itself, and get the pages with no login. The key file or a shell of that user gives the same access. A process of another user still needs the key.

1. In the proxy site, use this `route` block in place of the one above. Change the same ports and cookie names, and use the address of your Authentik server.

   ```caddyfile
       route {
           respond @outside "Private network access only" 403
           request_header -X-Authentik-*
           forward_auth authentik-server:9000 {
               uri /outpost.goauthentik.io/auth/caddy
               copy_headers X-Authentik-Username
           }
           request_header @cookie_refused -Cookie
           reverse_proxy 127.0.0.1:6791 {
               header_up -Authorization
               header_up Cookie "^(?:.*?(?:^|;)[ \t]*(tenant_servr_6790=[A-Za-z0-9_-]+)[ \t]*(?:;.*)?|.*)$" "$1"
           }
       }
   ```

   The line `request_header -X-Authentik-*` must stand before `forward_auth`: it removes the headers that a client sends itself. `copy_headers` then adds the user name from the answer of Authentik. Add no `header_up -X-Authentik-*` line, because it removes that name too. The SSH forward stays as it is. A forward key with `permitopen="127.0.0.1:<port>"` needs no change.
2. On the computer of servr, add your Authentik user name by hand to `~/.config/tenant-servr/config.json`, and keep the other keys. Each name in this list gets the admin login of servr:

   ```json
   {"publicAuthentikUsers": ["<your Authentik user name>"]}
   ```

3. When `publicOrigin` is already active, you need no restart: servr reads the list at each request that has the header. A name that you remove loses its access at once.

**Log out** then ends only the session of servr. While Authentik still holds its session, the next page opens without the key, and the logout page says so. To end both, also sign out of Authentik, for example at `/outpost.goauthentik.io/sign_out` on the public origin.

## Show a page in a frame of another site

First set up [the public origin](#set-it-up) with its rules, because the key `frameParent` counts only for its requests. Without the key, a browser shows no page of servr in a frame of another site. The key names the one origin that may frame a few pages, for example the origin of your start page. [The reference](proxy-reference.md#frames) lists these pages.

Warning: a script of the origin in `frameParent` can trick you into a click in the framed page. Name only an origin that you control.

1. Add the key by hand to `~/.config/tenant-servr/config.json`, and keep the other keys. The Configuratr page cannot change it.

   ```json
   {"frameParent": "https://start.example.org"}
   ```

2. Restart servr, because it reads the key only at its start:

   ```bash
   servr off
   servr start
   ```

   With the [user service](user-service.md), run `systemctl --user start tenant-servr` in place of `servr start`.

When the frame is empty or shows the login page of the proxy, you have no valid login. Open the public origin in a tab of its own, log in, and load the frame again. The frame stays empty when a login page refuses to be framed, as `/login` of servr does.
