# mailflow-mcp

An MCP server for [MailFlow](https://github.com/maathimself/mailflow) webmail. It lets Claude (or any MCP client) read your mailboxes, organize them and save plain-text drafts, through MailFlow's personal API tokens. **It cannot send or delete mail**: MailFlow's token API has no route that does, and this server only calls the routes it needs. You review each draft in MailFlow and send it there.

| Scope | Tools |
|---|---|
| read | `list_accounts`, `list_folders`, `list_messages`, `get_message`, `get_thread`, `search_messages`, `search_contacts`, `unread_counts`, `category_counts` |
| organize | `mark_read`, `star_messages`, `archive_messages`, `move_messages`, `snooze_message`, `unsnooze_message`, `set_category` |
| draft | `create_draft` |

The token's scopes decide what a client may do: a tool whose scope the token lacks is refused by MailFlow, and the answer names the scope. MailFlow never lets a token move mail into Trash, Junk, Drafts or Snoozed.

## Documentation

[mailflow-mcp.marceltov.de](https://mailflow-mcp.marceltov.de/): [quick start](https://mailflow-mcp.marceltov.de/getting-started/), [connect a client](https://mailflow-mcp.marceltov.de/connecting/), [tools](https://mailflow-mcp.marceltov.de/tools/), [security](https://mailflow-mcp.marceltov.de/security/), [troubleshooting](https://mailflow-mcp.marceltov.de/troubleshooting/).

It is one container next to MailFlow; the [quick start](https://mailflow-mcp.marceltov.de/getting-started/) has the compose file. The sign-in is built in and turned on by `MCP_BASE_URL` and `MCP_OAUTH_SECRET`; don't publish the server without it. Once it runs:

```bash
claude mcp add mailflow --scope user --transport http https://mailflow-mcp.example.org/mcp
```

then `/mcp` to sign in with a MailFlow API token.

Not made or endorsed by MailFlow's authors; the icon is MailFlow's. License: AGPL-3.0-or-later. Runs on [Sesamcp](https://github.com/Marceltov/sesamcp).
