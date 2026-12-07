---
status: accepted
date: 2026-11-30
decision-makers: Marcel Bruckner
---

# The sign-in is built in

Replaces, for new setups, the SesaMCP service in front of this server (ADR 0004).

## Context and Problem Statement

Setting the server up took a second container and a YAML file that configures another product. People want to set up the MailFlow server and nothing else.

## Considered Options

* SesaMCP's sign-in inside the server, as paperless-ngx-mcp does
* the YAML file as a download, or an image of SesaMCP with it baked in: still a second container

## Decision Outcome

The first. `MCP_BASE_URL` and `MCP_OAUTH_SECRET` turn it on, in SesaMCP's `oauth` mode: the token is tried on MailFlow's `/api/api-tokens/self`, and only tokens this server issued get in. A raw `mfat_…` token does not, so the trap of `static_tokens` (a client that looks connected while every call fails) is gone.

Without both variables the server stays in token mode as before, so a deployment with its own sign-in in front is not affected. With one of them it does not start.

### Consequences

* Good: one container, environment variables only.
* Neutral: the server now stores logins, encrypted, in a volume at `/data`.
* Bad: whoever reads both the volume and the secret has the tokens. Before, that was true of the container in front.
