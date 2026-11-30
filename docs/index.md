---
hide:
  - toc
---

<div class="mf-hero" markdown>

# Claude writes the letter, you send it

<p class="mf-hero__lead">mailflow-mcp gives Claude, or any MCP client, your <a href="https://github.com/maathimself/mailflow">MailFlow</a> webmail: all your mailboxes to read, search and organize, and drafts to prepare. It cannot send or delete mail.</p>

[Set it up](getting-started.md){ .md-button .md-button--primary } [Connect a client](connecting.md){ .md-button }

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

Look at the last arrow: sending is yours, in MailFlow. No tool does it.

- **[Tools](tools.md):** 17, in three scopes: read, organize, draft.
- **[Security](security.md):** what your token allows, and what nothing here can do.
- **[How it works](how-it-works.md):** who checks the token, and where it goes.
