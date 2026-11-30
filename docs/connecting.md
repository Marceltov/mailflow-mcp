# Connect a client

Create a token in MailFlow (Settings → Security → API tokens) with the [scopes](tools.md) the client should have. Then add the server; the sign-in page that opens takes the token.

=== "claude.ai"

    Settings → Connectors → Add custom connector, with `https://mailflow-mcp.example.org/mcp`.

=== "Claude Code"

    Run the command, then `/mcp` to sign in.

    ```bash
    claude mcp add mailflow --scope user --transport http \
      https://mailflow-mcp.example.org/mcp
    ```

## What happens at the sign-in

```mermaid
sequenceDiagram
  actor P as You
  participant C as Client
  participant S as mailflow-mcp
  participant B as MailFlow
  P->>C: add the server
  C->>S: connect without a token
  S-->>C: 401, sign in here
  P->>S: the sign-in page, with your mfat_ token
  S->>B: try the token
  B-->>S: valid
  S-->>C: a login token
```

Follow your token: it goes to mailflow-mcp, which tries it on MailFlow and stores it encrypted. The client only ever holds the login token. [What happens on a tool call](how-it-works.md#a-tool-call)

## Renewing the token

MailFlow limits a token confirmed by single sign-on to 30 days at most. After that, create a new one and sign in to the connector again. If MailFlow refuses to create it, see [Troubleshooting](troubleshooting.md#mailflow-wont-create-a-token).
