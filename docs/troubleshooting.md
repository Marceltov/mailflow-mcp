# Troubleshooting

## A tool answers 401 or 403

401: the token is invalid, revoked or expired. Create a new one in MailFlow and sign in to the connector again. 403: usually the token lacks a scope, and the message names it.

## The sign-in page says MailFlow is unreachable

`MAILFLOW_URL` has to lead to MailFlow's backend from inside the container, so both need to be on the same Docker network.

## The container doesn't start

`docker compose logs mailflow-mcp` names the reason: `MCP_BASE_URL` and `MCP_OAUTH_SECRET` are set both or not at all, and the URL is HTTPS.

## MailFlow won't create a token

With Authentik as the provider, MailFlow may say "Sign in again at your provider to confirm" while Authentik never asked for your password. **Sign out of Authentik itself**, sign in to MailFlow and confirm again. Signing out of MailFlow only is not enough.

```mermaid
sequenceDiagram
  actor P as You
  participant M as MailFlow
  participant A as Authentik
  P->>M: Confirm, first time
  M->>A: ask for the password again
  A-->>P: password, please
  A-->>M: a login made just now
  Note over M: accepted
  P->>M: Confirm, later in the same session
  M->>A: ask for the password again
  A-->>M: the old login, without asking
  Note over M: refused: older than 60 seconds
```

Compare the two halves: the second time Authentik doesn't ask. It remembers the login it replaced and never forgets it ([goauthentik/authentik#27825](https://github.com/goauthentik/authentik/issues/27825), seen with 2026.8.7; for MailFlow's side, [maathimself/mailflow#835](https://github.com/maathimself/mailflow/issues/835)).

## The client can't connect, the proxy logs "unexpected EOF"

Version 0.2.2 cut off every answer. Use 0.3.0 or later.

## Claude describes tools that are out of date

claude.ai keeps the server's instructions from when the connector was added. Remove the connector and add it again.
