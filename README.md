# mailflow-mcp

An MCP server for [MailFlow](https://github.com/maathimself/mailflow) webmail. It lets Claude (or any MCP client) read your mailboxes, organize them and save plain-text drafts, through MailFlow's personal API tokens. **It cannot send or delete mail**: MailFlow's token API has no route that does, and this server only calls the routes it needs. You review each draft in MailFlow and send it there.

| Scope | Tools |
|---|---|
| read | `list_accounts`, `list_folders`, `list_messages`, `get_message`, `get_thread`, `search_messages`, `search_contacts`, `unread_counts`, `category_counts` |
| organize | `mark_read`, `star_messages`, `archive_messages`, `move_messages`, `snooze_message`, `unsnooze_message`, `set_category` |
| draft | `create_draft` |

The token's scopes decide what a client may do: a tool whose scope the token lacks is refused by MailFlow, and the answer names the scope. MailFlow never lets a token move mail into Trash, Junk, Drafts or Snoozed.

## Run it next to MailFlow

```yaml
services:
  mailflow-mcp:
    image: ghcr.io/marceltov/mailflow-mcp:latest
    restart: unless-stopped
    environment:
      MAILFLOW_URL: http://mailflow-backend:3000          # MailFlow's backend on the compose network
      MAILFLOW_PUBLIC_URL: https://mail.example.org       # where you open MailFlow, for links in results
```

The server holds no secret and checks no token when a client connects. **Don't publish it directly:** put a sign-in in front, as below.

| Variable | Default | |
|---|---|---|
| `MAILFLOW_URL` | `http://mailflow-backend:3000` | MailFlow's backend |
| `MAILFLOW_PUBLIC_URL` | `MAILFLOW_URL` | base of the links in tool results (`/?m=<Message-ID>`) |
| `MAILFLOW_VERIFY_TLS` | `true` | `false` turns certificate checks off; the OS trust store is used otherwise |
| `MAILFLOW_TIMEOUT` | `60` | seconds per MailFlow call |
| `MCP_HOST`, `MCP_PORT`, `MCP_PATH` | `0.0.0.0`, `8082`, `/mcp` | where the server listens |

`GET /health` answers `ok` without a token.

## Put a sign-in in front

[Sesamcp](https://github.com/Marceltov/sesamcp) asks the person for their MailFlow API token, tries it on MailFlow, and gives the client a token of its own ([how to run it](https://sesamcp.marceltov.de/getting-started/)). Its configuration for this server:

```yaml
service_name: MailFlow
upstream: http://mailflow-mcp:8082/mcp
fields:
  - {name: token, label: API token, type: password, required: true}
login:
  verify:
    request:
      url: http://mailflow-backend:3000/api/api-tokens/self
      headers: {Authorization: "Bearer {token}"}
upstream_headers: {Authorization: "Bearer {token}"}
health: http://mailflow-mcp:8082/health
```

- **`login.verify`, not `login.upstream`:** this server answers `initialize` to anyone, so `login.upstream` would let any text in.
- **No `static_tokens`:** any other token would be passed on to MailFlow. The client would look connected, every call would fail, and it would never ask for a sign-in.

```mermaid
sequenceDiagram
  participant C as Client
  participant S as Sesamcp
  participant M as mailflow-mcp
  participant B as MailFlow
  C->>S: connect without a token
  S-->>C: 401, sign in here
  C->>S: sign-in form with the mfat_ token
  S->>B: try the token
  B-->>S: valid
  S-->>C: Sesamcp's own token
  C->>S: tool call with Sesamcp's token
  S->>M: the same call with the mfat_ token
  M->>B: API call with the mfat_ token
  B-->>M: data, or 401 / 403
  M-->>S: result
  S-->>C: result
```

Read it top to bottom: the `mfat_…` token is tried once at the sign-in, and after that the client only ever holds Sesamcp's token.

## Connect a client

Create a token in MailFlow (Settings → Security → API tokens) with the scopes the client should have (read, organize, draft). Add the server and paste the token into the sign-in page that opens:

- **claude.ai:** add a custom connector with `https://mailflow-mcp.example.org/mcp`.
- **Claude Code:** run the command, then `/mcp` to sign in.

  ```bash
  claude mcp add mailflow --scope user --transport http https://mailflow-mcp.example.org/mcp
  ```

MailFlow limits a token confirmed by single sign-on to 30 days at most; after that, create a new one and sign in again.

**MailFlow says "Sign in again at your provider to confirm" and Authentik didn't ask for your password?** Sign out of Authentik itself, sign in to MailFlow again and confirm. Authentik 2026.8.7 forces the password only once per session ([goauthentik/authentik#27825](https://github.com/goauthentik/authentik/issues/27825)).

## Development

```bash
cd app && uv run pytest -q
cd app && MAILFLOW_URL=https://mail.example.org MAILFLOW_TOKEN=mfat_… uv run python ../dev/live-smoke.py   # read-only
dev/check-allowlist.sh   # has MailFlow's token allowlist changed upstream?
```

License: AGPL-3.0-or-later. Runs on [Sesamcp](https://github.com/Marceltov/sesamcp).
