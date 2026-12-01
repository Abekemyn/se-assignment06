// Node-RED settings for the Assignment #06 low-code implementation.
// Security posture:
//  - binds 127.0.0.1 only (never 0.0.0.0);
//  - the editor/admin API lives under /_editor and is NOT proxied by nginx,
//    so it is not publicly reachable; nginx exposes only /api/appointment;
//  - an optional admin password (bcrypt hash via env A6_ADMIN_HASH) adds defence in depth.
// No secrets are committed: the hash and credentialSecret come from the environment.
module.exports = {
  uiHost: "127.0.0.1",
  uiPort: parseInt(process.env.A6_NR_PORT || "8121", 10),
  httpAdminRoot: "/_editor",
  httpNodeRoot: "/",
  flowFile: "flows.json",
  userDir: process.env.A6_NR_USERDIR || (__dirname + "/runtime"),
  credentialSecret: process.env.A6_CRED_SECRET || "a6-placeholder-no-credentials-in-flow",
  functionGlobalContext: { crypto: require("crypto") },
  logging: { console: { level: "info", metrics: false, audit: false } },
  editorTheme: { tours: false, palette: { editable: false } },
  adminAuth: process.env.A6_ADMIN_HASH ? {
    type: "credentials",
    users: [{ username: "admin", password: process.env.A6_ADMIN_HASH, permissions: "*" }]
  } : undefined
};
