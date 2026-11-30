# How it works

mailflow-mcp is one Python module with hand-written tools: MailFlow has no OpenAPI spec to generate them from. The sign-in in front is a service of its own; both build on [Sesamcp](https://sesamcp.marceltov.de/).

```mermaid
flowchart TD
  S[Sign-in] -->|call with mfat_ token| A
  subgraph P["mailflow-mcp"]
    A[HTTP app] -->|arguments| T[17 tools]
    T -->|route| G[GuardedTransport:<br/>only ALLOWED_CALLS]
  end
  G -->|API call| B[MailFlow backend]
```

From top to bottom: the sign-in decides who gets in, the tools shape the call, and the transport refuses every route that isn't on the list.

## A tool call

```mermaid
sequenceDiagram
  participant C as Client
  participant S as Sign-in
  participant M as mailflow-mcp
  participant B as MailFlow
  C->>S: tool call with the login token
  S->>M: the same call with the mfat_ token
  M->>B: API call with the mfat_ token
  B-->>M: data, or 401 / 403
  M-->>S: result
  S-->>C: result
```

The sign-in swaps the tokens, MailFlow judges the `mfat_…` token on every call. How the login token comes about is in [Connect a client](connecting.md#what-happens-at-the-sign-in).

## What it stores

Nothing. The token arrives with each request and goes on to MailFlow as `Authorization: Bearer`. The logins are in the sign-in's volume ([Security](security.md)).

## Keeping up with MailFlow

MailFlow's token API changes with its releases. A daily CI job compares MailFlow's allowlist with a recorded copy, and `dev/live-smoke.py` calls the read tools against a real instance ([Development](development.md)).
