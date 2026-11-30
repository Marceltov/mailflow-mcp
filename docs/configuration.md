# Configuration

mailflow-mcp is configured by environment variables only.

| Variable | Default | |
|---|---|---|
| `MAILFLOW_URL` | `http://mailflow-backend:3000` | MailFlow's backend |
| `MAILFLOW_PUBLIC_URL` | `MAILFLOW_URL` | base of the links in tool results (`/?m=<Message-ID>`) |
| `MAILFLOW_VERIFY_TLS` | `true` | `false` turns certificate checks off; the OS trust store is used otherwise |
| `MAILFLOW_TIMEOUT` | `60` | seconds per MailFlow call |
| `MCP_BASE_URL` | *(unset)* | the public URL of this server, without `/mcp`. HTTPS, or plain http for localhost |
| `MCP_OAUTH_SECRET` | *(unset)* | encrypts the stored logins. Changing it signs every client out |
| `MCP_PROXY_HOPS` | `1` | reverse proxies in front; wrong logins are counted per client address |
| `MCP_HOST`, `MCP_PORT`, `MCP_PATH` | `0.0.0.0`, `8082`, `/mcp` | where the server listens |
| `MCP_ALLOWED_HOSTS` | any | comma-separated `host[:port]` values the server answers to |

`GET /health` answers `ok` without a token. The defaults for host and port are the image's; outside it the port is 8081.

## The sign-in

`MCP_BASE_URL` and `MCP_OAUTH_SECRET` together turn it on; with only one of them the server does not start. The logins are stored encrypted in `/data/oauth`, so mount a volume at `/data`.

Without both, there is no sign-in page: a client sends a MailFlow token as `Authorization: Bearer mfat_…` with every request. Use that only on a network you trust, or behind a sign-in of your own.
