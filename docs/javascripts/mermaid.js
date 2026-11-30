// Material reuses a `mermaid` already on the page (pinned in mkdocs.yml). Fill the gaps in its
// theme, where Mermaid's own purple and grey would show.
(() => {
  if (typeof mermaid === "undefined") return;
  const rules = `
    .actor-line { stroke: var(--md-mermaid-sequence-actor-line-color) !important; }
    marker[id$="arrowhead"] path { fill: var(--md-mermaid-sequence-message-line-color) !important; stroke: none !important; }
    marker[id$="crosshead"] path { stroke: var(--md-mermaid-sequence-message-line-color) !important; }
    .node rect, .node polygon, .node path { stroke: var(--md-mermaid-edge-color) !important; }
    .node rect, .cluster rect { rx: 12px; ry: 12px; }
    .cluster rect { fill: var(--md-default-bg-color) !important; stroke: var(--md-mermaid-edge-color) !important; stroke-dasharray: 4 3; }
    .edgeLabel, .edgeLabel p { color: var(--md-mermaid-label-fg-color); }
  `;
  const initialize = mermaid.initialize.bind(mermaid);
  mermaid.initialize = (config = {}) =>
    initialize({ ...config, themeCSS: (config.themeCSS ?? "") + rules });
})();
