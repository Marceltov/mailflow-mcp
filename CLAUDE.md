# CLAUDE.md

MCP server for [MailFlow](https://github.com/maathimself/mailflow) over its personal API tokens (#617): read mail, organize it and save plain-text drafts; the token's scopes decide which. One module, `app/server.py`; FastMCP over streamable HTTP, `httpx2`, config from the environment only. The sign-in, the token gate, the token on every call, the Host allowlist, `/health` and the HTTP app come from [SesaMCP](https://github.com/Marceltov/sesamcp) (ADR 0004, 0005), unchanged: no gate or middleware of its own. `MCP_BASE_URL` and `MCP_OAUTH_SECRET` turn the sign-in on: the `mfat_…` token is stored encrypted in `/data/oauth`, and only tokens the server issued get in. Without them (token mode) it forwards the client's `mfat_…` token; keep that working, deployments with a sign-in of their own in front rely on it.

## Commands

```bash
cd app && uv run pytest -q                                   # unit tests, fake MailFlow, no network
cd app && uv run ruff format --config ../ruff.toml . ../dev && uv run ruff check --config ../ruff.toml . ../dev
cd app && MAILFLOW_URL=https://mail.example.org MAILFLOW_TOKEN=… uv run python ../dev/live-smoke.py   # read-only, after a MailFlow update
cd app && MAILFLOW_URL=… uv run python server.py              # serve on :8081/mcp, /health open
docker build -t mailflow-mcp:local .                          # the image CI publishes as ghcr.io/marceltov/mailflow-mcp
dev/check-allowlist.sh [--update]                             # MailFlow's token allowlist changed upstream? (daily in CI)
```

CI (`.github/workflows/publish.yml`): tests and Ruff on every push and PR; every branch push publishes `:<branch>`, a `v*` tag `:X.Y.Z`/`:X.Y`.

## Rules that are easy to break

- **Never a send tool**, and nothing that deletes mail or moves it into Trash or Junk (organize tools stay within MailFlow's guards, ADR 0002). `ALLOWED_CALLS` lists every MailFlow route the server may call; `GuardedTransport` refuses the rest before the request leaves. Adding a route means adding it there, and it must be on MailFlow's `backend/src/services/apiTokenAllowlist.js`.
- **Against a live instance, only read.** `dev/live-smoke.py` calls read tools only and prints shapes, never mail content. Organize tools change the user's mail: against a live instance only what the user asked for. A draft against the live instance only after the user has seen its full text.
- **Drafts follow MailFlow's composer**: reply headers, quote format and alias choice mirror `frontend/src/utils/composeFromMessage.js`; signature off is `editedSignature: ""`; the account's automatic Cc/Bcc are added. MailFlow's draft guard (`middleware/apiTokenGuards.js`) refuses HTML, attachments and replacing a draft.

## Docs

The site is `docs/` with `mkdocs.yml` (Material, published from `main` to mailflow-mcp.marceltov.de). A change to a tool, a setting or the sign-in changes its page in the same pull request. Build: `uvx --with mkdocs-material==9.7.7 --with 'mkdocs<2' mkdocs build --strict`.

Diagrams are Mermaid in the page and drawn as SVG by `docs_hooks/diagrams.py`, which knows only part of the syntax. SesaMCP is one library used: the docs name it once, in How it works, and never ask the reader to configure it.

## Conventions left out

- The ADRs are not in the menu; Development lists them, collapsed.

- The docs site wears MailFlow's look (its colours, Syne, Inter, the gradient line, the glow) instead of a palette of its own and Atkinson, as the maintainer asked; the icon is MailFlow's own `favicon.svg` (AGPL-3.0, as this repository; copies in `docs/assets` and `app`).
- No values and roadmap pages yet, as in the sibling servers: what they say is the maintainer's to decide.

- No `src/` layout or build backend (`package = false`): the single-module shape of paperless-ngx-mcp, chosen on purpose.
- No OpenAPI spec: MailFlow has none and the tools are hand-written against its route handlers.
- MCP first, partly: `guidance` only on results where the call has something to say (a draft saved or previewed, a cut body, an empty search or list, stale counts), never on every tool; and a MailFlow link (`url`, `/?m=<Message-ID>`, built from `MAILFLOW_PUBLIC_URL`) only on `get_message`, `get_thread` and `create_draft`, not on every list row, where it would cost context in every call.
