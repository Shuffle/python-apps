# BrowserBox Link

One action, `open_in_browserbox`. It takes a suspicious http(s) address and returns your BrowserBox login link with that address added as the documented `url=` parameter (docs.browserbox.io/customization). An analyst clicks the returned link and the page opens inside your team's BrowserBox instead of on their laptop.

BrowserBox is commercial software from DOSAYGO and needs a licence. This app does not include one, and it was written with AI assistance.

## What it does

- Checks `suspicious_url` starts with `http://` or `https://`, has a host, and has no spaces or control characters. `javascript:`, `file:` and `data:` are rejected.
- Percent-encodes the whole address and appends `url=...` to the login link. The token in the login link is not changed.
- Never fetches either address. It makes no network calls of its own and writes nothing to a log.
- Returns JSON: `{"success": true, "link": "..."}` or `{"success": false, "reason": "..."}`.

## Read this before using it: the result is a credential

The BrowserBox login link carries access to a browser session, and the returned link carries the same access. We ran the app on a real Shuffle server (2026-12-16, below) and looked for a made-up token in every place we could reach. What we saw:

- **Saved authentication entry:** masked. Admin and ordinary user both get `Secret. Replaced during app execution!`. In the stock `.env` the database copy is plain text; with `SHUFFLE_ENCRYPTION_MODIFIER` set it is encrypted. Set it before you save the link.
- **Action input, workflow definition and workflow JSON:** absent. The `login_link` parameter is empty in the execution record and in the workflow, so a workflow export does not carry it.
- **Action result:** visible, in clear text, to the admin and to an ordinary user of the same organization, in the execution list API and the execution results stream. It is stored in the execution database. This is the one place the app cannot avoid, because the result is the link.
- **Server, app and worker container logs:** absent. We searched all containers after runs.
- **While a run is in flight** the backend keeps the decrypted link in the stored execution document until the run finishes. The API view stays masked. A run that never finishes keeps it in the database.

Shuffle documents no setting that keeps one action's result out of execution views. Its KMS "native actions" are the only documented run that is not stored, and this app is not one. So: anyone in your Shuffle organization who can list executions can read every link this app returns, and so can any later step you connect it to (a ticket, a chat message, an email). If you cannot accept that, use a BrowserBox login that is scoped to one analyst or short-lived, and run the workflow in an organization only that analyst belongs to.

## Files

`api.yaml`, `src/app.py`, `src/linkcore.py` (pure link building), `Dockerfile`, `requirements.txt` (`shuffle-sdk==0.0.40`). The test scripts are not part of this pull request.

## What was tested (2026-12-16)

On a Hetzner arm64 Ubuntu 24.04 box with `shuffle-sdk` 0.0.40 from PyPI, the app ran under the SDK's own web entry point (`SHUFFLE_SWARM_CONFIG=run`, `POST /api/v1/run`) against a mock backend that recorded the results. Login link: a made-up `https://bbx.example.test:9999/login?token=FAKE-...`.

| Input | Result |
|---|---|
| `https://example.com/report` | link returned; decoded `url=` equals the input |
| `https://example.com/a%20b?x=1&y=2#frag&z=%26%23` | link returned; `&`, `#`, `%` survive; decoded `url=` equals the input |
| `hello world` | rejected |
| `javascript:alert(1)`, `file:///etc/passwd`, `data:text/html,...` | rejected |

The fake token did not appear in the app's DEBUG log.

## Tested on a real Shuffle server (2026-12-16)

Shuffle's own `docker compose` from github.com/Shuffle/Shuffle (commit 9d11d69, arm64, Ubuntu 24.04, ports bound to 127.0.0.1). The app folder went into `shuffle-apps/`, and the Apps page Reload route (`/api/v1/apps/run_hotload`) built `frikky/shuffle:browserbox-link_1.0.0` and registered the app. A workflow ran the action on `https://example.com/report?a=1&b=2` (link returned, `url=` encoded) and on `javascript:alert(1)` (rejected). The credential findings above come from this run;

Two Shuffle quirks seen: plain `docker compose up -d` stops because the `shuffle-security` service has `build: .` and no Dockerfile, so we started `opensearch backend frontend orborus` by name. After a backend restart, a run queued at that moment stayed `EXECUTING` until Orborus was restarted.

## Your BrowserBox login link must be an https address

BrowserBox's viewer connected only over HTTPS, at the address BrowserBox was configured for. In our test, the same login link over plain HTTP loaded the page but the viewer's WebSocket was closed before the handshake and no picture appeared. Use a login link that is an https address and already works in your browser, then save that as `login_link`.

## Tested with a licensed BrowserBox (2026-12-16)

On a test server behind an nginx HTTPS proxy, a licensed BrowserBox opened a login link with `&url=https%3A%2F%2Fexample.com%2F` added, and the viewer showed https://example.com/. That link was built the same way this app builds it (login link plus the percent-encoded `url=`), but it was not a link returned by the app. We did not run the app's output into a licensed session.

## Not tested

- Opening a link returned by the app (as opposed to one built the same way) in a licensed BrowserBox session.
- The Shuffle web pages by eye. We checked the API calls the pages use, not the rendered screens, and we did not click Export in the workflow editor (we read the workflow JSON from the API).
- The free edition's role limits beyond one ordinary user, and Shuffle Cloud or a multi-organization setup.
