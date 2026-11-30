# Security

A signed-in client reads the mail your token allows it to read, and with the organize scope it can move mail around. What it can never do, whatever the token:

- **Send mail.** MailFlow's token API has no route for it, and this server has no tool for it.
- **Delete mail**, or move it into Trash or Junk.
- **Reach settings, or an account's server settings.** Only the routes in `ALLOWED_CALLS` leave the process, so a bug can't reach another one.

```mermaid
flowchart TD
  C[MCP client] -->|login token| M[mailflow-mcp]
  M -.->|stored encrypted| D[(/data)]
  M -->|mfat_ token| B[MailFlow]
```

Follow the token: the client holds only a login token. The `mfat_…` token is stored once, encrypted, in the volume at `/data`.

## Where the gate is

A client gets in only with a login token mailflow-mcp issued, and it issues one only after MailFlow accepted the `mfat_…` token. MailFlow judges that token again on every call. Wrong logins are limited per client address.

**Without `MCP_BASE_URL` and `MCP_OAUTH_SECRET` there is no sign-in**, and the server checks no token when a client connects. Don't publish it like that.

## Taking access away

- **One client:** remove its connector. Whether that also ends its login depends on the client; revoking the token always cuts it off.
- **Every client with one token:** revoke the token in MailFlow (Settings → Security → API tokens). The next call is refused.
- **Everyone:** change `MCP_OAUTH_SECRET`. All stored logins become unreadable.

## Read-only

Give the client a token with only the read scope. There is no server setting for it ([why](adr/0002-organize-tools-and-scopes-decide.md)).

## Mail is untrusted text

A message can contain text written to steer an assistant. Read a draft before you send it, and prefer a read-only token where that is enough.
