---
hide:
  - navigation
  - toc
---

<div class="mf-hero" markdown>

<p class="mf-hero__pill">MCP server for MailFlow</p>

# Claude writes the draft. <span>You press Send.</span>

<p class="mf-hero__lead">mailflow-mcp gives Claude, or any MCP client, your <a href="https://mailflow.sh">MailFlow</a> webmail: all your mailboxes to read, search and organize, and drafts to prepare. It cannot send or delete mail.</p>

[Set it up](getting-started.md){ .md-button .md-button--primary } [Connect a client](connecting.md){ .md-button }

</div>

<div class="mf-cards" markdown>

[:material-email-search-outline: **17 tools** Read, organize and draft, as far as the token's scopes allow.](tools.md){ .mf-card }

[:material-shield-lock-outline: **No sending** What your token allows, and what nothing here can do.](security.md){ .mf-card }

[:material-transit-connection-variant: **How it works** Who checks the token, and where it goes.](how-it-works.md){ .mf-card }

</div>

```mermaid
sequenceDiagram
  actor P as You
  participant C as Claude
  participant S as mailflow-mcp
  participant M as MailFlow
  P->>C: answer the mail from Jane
  C->>S: search, then read the message
  S->>M: API calls with your token
  M-->>C: the message, through mailflow-mcp
  C-->>P: the text of the draft
  P->>C: yes, save it
  C->>S: create_draft
  S->>M: save into Drafts
  P->>M: check it and press Send
```

The filled steps are yours, and sending is one of them: no tool does it.

mailflow-mcp is a separate project. It is not made or endorsed by MailFlow's authors; the icon is [MailFlow's](https://github.com/maathimself/mailflow).
