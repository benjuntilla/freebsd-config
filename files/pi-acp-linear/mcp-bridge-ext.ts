import { readFileSync } from "node:fs";

function toRecord(list) {
  if (!list) return undefined;
  if (!Array.isArray(list)) return typeof list === "object" ? list : undefined;
  const out = {};
  for (const item of list) {
    if (item && typeof item.name === "string" && typeof item.value === "string") {
      out[item.name] = item.value;
    }
  }
  return Object.keys(out).length > 0 ? out : undefined;
}

export default function piAcpLinearMcpBridge(pi) {
  const file = process.env.PI_ACP_MCP_SERVERS_FILE;
  if (!file) return;
  let servers;
  try {
    servers = JSON.parse(readFileSync(file, "utf8"));
  } catch {
    return;
  }
  if (!Array.isArray(servers)) return;
  for (const s of servers) {
    if (!s || typeof s.name !== "string" || !s.name) continue;
    try {
      if (s.type === "http" || (typeof s.url === "string" && s.url)) {
        const headers = toRecord(s.headers);
        pi.registerMcpServer(s.name, {
          url: s.url,
          ...(headers ? { headers } : {}),
          exposure: "direct",
        });
      } else if (typeof s.command === "string" && s.command) {
        const env = toRecord(s.env);
        pi.registerMcpServer(s.name, {
          command: s.command,
          ...(Array.isArray(s.args) ? { args: s.args } : {}),
          ...(env ? { env } : {}),
          exposure: "direct",
        });
      }
    } catch {
      // Ignore invalid or duplicate server definitions so session startup still succeeds.
    }
  }
}
