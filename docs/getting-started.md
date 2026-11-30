# Quick start

You need a running MailFlow 4.3 or later (personal API tokens), Docker Compose, and a reverse proxy with HTTPS. mailflow-mcp is one container next to MailFlow.

```mermaid
flowchart TD
  C[MCP client] -->|HTTPS| R[Reverse proxy]
  subgraph N["Docker network"]
    M[mailflow-mcp] -->|API calls| B[MailFlow backend]
  end
  R -->|port 8082| M
```

## 1. Add the container

In the compose file that runs MailFlow:

```yaml
services:
  mailflow-mcp:
    image: ghcr.io/marceltov/mailflow-mcp:latest
    restart: unless-stopped
    environment:
      MAILFLOW_URL: http://mailflow-backend:3000
      MAILFLOW_PUBLIC_URL: https://mail.example.org
      MCP_BASE_URL: https://mailflow-mcp.example.org
      MCP_OAUTH_SECRET: ${MCP_OAUTH_SECRET}
    volumes:
      - mailflow-mcp:/data
    ports:
      - "8082:8082"

volumes:
  mailflow-mcp:
```

Set the three addresses: MailFlow's backend service, where you open MailFlow, and where clients reach this server. The secret encrypts the stored logins; put it in the `.env` file beside the compose file:

```bash
echo "MCP_OAUTH_SECRET=$(openssl rand -hex 32)" >> .env
```

If MailFlow's services name a network, give this one the same. Then start it with `docker compose up -d mailflow-mcp`, and point your reverse proxy for `mailflow-mcp.example.org` at port 8082. Every variable is in [Configuration](configuration.md).

## 2. Check it

```bash
curl https://mailflow-mcp.example.org/health
curl -i -X POST https://mailflow-mcp.example.org/mcp
```

The first answers `ok`, the second 401: nobody gets in without signing in. Then [connect a client](connecting.md).
